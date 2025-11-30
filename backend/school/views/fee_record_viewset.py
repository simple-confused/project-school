import logging
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from decimal import Decimal, InvalidOperation
from django.core.signing import Signer, BadSignature
from django.http import HttpResponse
from django.shortcuts import redirect
from django.conf import settings

from school.models import FeeRecord, Student
from school.serializers.model_serializers import FeeRecordSerializer
from school.permissions import IsSubscriptionActive, IsSuperUser, IsSchoolAdmin, IsStudentUser
from school.pagination import StandardResultsSetPagination

# Initialize loggers
logger = logging.getLogger('school.api')
logger_security = logging.getLogger('school.security')
security_logger = logging.getLogger('security')


class FeeRecordViewSet(viewsets.ModelViewSet):
    """
    ViewSet for FeeRecord CRUD operations.
    
    Permissions:
    - Superuser: Access to all schools
    - School Admin: Full CRUD on own school's fee records
    - Staff: Read-only access to own school's fee records
    - Student: Read-only access to own fee records only
    
    Features:
    - Auto-filter by school
    - Search by student name, admission_no
    - Filter by month, year, academic_year, paid status, student
    - Mark fee as paid
    - Unpaid/Paid fee lists
    - Calculate final amount (total + late_fee - discount)
    """
    
    queryset = FeeRecord.objects.all()
    serializer_class = FeeRecordSerializer
    permission_classes = [IsAuthenticated, IsSubscriptionActive]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['month', 'year', 'academic_year', 'paid', 'student', 'school']
    search_fields = ['student__first_name', 'student__last_name', 'student__admission_no', 'academic_year']
    ordering_fields = ['month', 'year', 'total_amount', 'paid_on', 'created_at']
    ordering = ['-year', '-month']
    pagination_class = StandardResultsSetPagination
    
    def get_queryset(self):
        """
        Filter fee records by school and user role.
        """
        user = self.request.user
        
        if user.is_superuser:
            # Superuser sees all fee records
            return FeeRecord.objects.select_related('school', 'student').all()
        
        if user.role == 'student' and user.linked_student:
            # Student sees only their own fee records
            return FeeRecord.objects.filter(student=user.linked_student).select_related('school', 'student')
        
        # School admin and staff see their school's fee records
        return FeeRecord.objects.filter(school=user.school).select_related('school', 'student')
    
    def get_permissions(self):
        """
        Set permissions based on action and user role.
        """
        if self.action in ['download_pdf', 'get_data_by_token']:
            # Public download with token - no authentication required
            return [AllowAny()]
        elif self.action in ['create', 'update', 'partial_update', 'destroy', 'mark_paid']:
            # Write operations require school_admin or superuser
            permission_classes = [IsAuthenticated, IsSubscriptionActive, IsSchoolAdmin | IsSuperUser]
        elif self.action in ['list', 'retrieve', 'unpaid', 'paid', 'my_fees']:
            # Read operations
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
        else:
            permission_classes = [IsAuthenticated, IsSubscriptionActive]
        
        return [permission() for permission in permission_classes]
    
    def list(self, request, *args, **kwargs):
        """List all fee records with pagination"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # Log query info for debugging
        logger.info(f"Fee records list | User: {request.user.username} | School: {request.user.school} | Count: {queryset.count()} | Params: {request.query_params}")
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })
    
    def create(self, request, *args, **kwargs):
        """
        Create a new fee record.
        """
        try:
            # Log incoming data for debugging
            logger.info(f"Fee record creation attempt | Data: {request.data} | User: {request.user.username} | School: {request.user.school}")
            
            serializer = self.get_serializer(data=request.data)
            
            # Try validation with detailed error logging
            if not serializer.is_valid():
                logger.error(f"Fee record validation errors: {serializer.errors}")
                return Response({
                    'error': 'Validation failed',
                    'details': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
            
            self.perform_create(serializer)
            
            school = request.user.school if not request.user.is_superuser else serializer.instance.school
            student = serializer.instance.student
            
            logger.info(
                f"Fee record created | Student: {student.full_name} (ID: {student.id}) | "
                f"Month: {serializer.data.get('month')}/{serializer.data.get('year')} | "
                f"Amount: {serializer.data.get('total_amount')} | "
                f"School: {school.name if school else 'By Superuser'} | By: {request.user.username}"
            )
            
            headers = self.get_success_headers(serializer.data)
            return Response({
                'message': 'Fee record created successfully',
                'fee_record': serializer.data
            }, status=status.HTTP_201_CREATED, headers=headers)
            
        except AttributeError as e:
            logger.error(f"AttributeError in fee record creation: {str(e)} | User: {request.user.username}")
            return Response({
                'error': 'User does not have an associated school. Please contact administrator.'
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            logger.error(f"Unexpected error in fee record creation: {str(e)} | User: {request.user.username}", exc_info=True)
            return Response({
                'error': 'An unexpected error occurred',
                'details': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def perform_create(self, serializer):
        """
        Auto-assign school to fee record.
        """
        if self.request.user.is_superuser:
            # Superuser must provide school_id
            serializer.save()
        else:
            # Auto-assign school for school_admin
            serializer.save(school=self.request.user.school)
    
    def retrieve(self, request, *args, **kwargs):
        """Get fee record details"""
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        
        # Calculate final amount
        final_amount = (
            Decimal(serializer.data['total_amount']) +
            Decimal(serializer.data['late_fee']) -
            Decimal(serializer.data['discount'])
        )
        
        response_data = serializer.data
        response_data['final_amount'] = str(final_amount)
        
        return Response({
            'fee_record': response_data
        })
    
    def update(self, request, *args, **kwargs):
        """Update fee record details"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        logger.info(
            f"Fee record updated | Student: {instance.student.full_name} (ID: {instance.student.id}) | "
            f"Month: {instance.month}/{instance.year} | "
            f"School: {instance.school.name} | By: {request.user.username} | Changes: {request.data.keys()}"
        )
        
        return Response({
            'message': 'Fee record updated successfully',
            'fee_record': serializer.data
        })
    
    def destroy(self, request, *args, **kwargs):
        """
        Delete fee record.
        """
        instance = self.get_object()
        
        student_name = instance.student.full_name
        fee_month = f"{instance.month}/{instance.year}"
        fee_id = instance.id
        school_name = instance.school.name
        
        self.perform_destroy(instance)
        
        logger.info(
            f"Fee record deleted | Student: {student_name} | Month: {fee_month} (ID: {fee_id}) | "
            f"School: {school_name} | By: {request.user.username}"
        )
        
        return Response({
            'message': f'Fee record for {student_name} ({fee_month}) deleted successfully'
        }, status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['get'])
    def unpaid(self, request):
        """
        GET /api/v1/school/fee-records/unpaid/
        
        List all unpaid fee records.
        """
        queryset = self.filter_queryset(self.get_queryset()).filter(paid=False)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def paid(self, request):
        """
        GET /api/v1/school/fee-records/paid/
        
        List all paid fee records.
        """
        queryset = self.filter_queryset(self.get_queryset()).filter(paid=True)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })
    
    @action(detail=True, methods=['post'])
    def mark_paid(self, request, pk=None):
        """
        POST /api/v1/school/fee-records/{id}/mark-paid/
        
        Mark a fee record as paid.
        
        Request Body:
        {
            "payment_mode": "cash",  // cash, online, cheque, card, bank_transfer
            "paid_on": "2025-11-02",  // optional, defaults to today
            "notes": "Transaction #: 123456"  // optional, for transaction details
        }
        """
        fee_record = self.get_object()
        
        if fee_record.paid:
            return Response({
                'error': 'This fee record is already marked as paid.'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        payment_mode = request.data.get('payment_mode', 'cash')
        paid_on = request.data.get('paid_on', timezone.now().date())
        notes = request.data.get('notes', '')
        
        # Validate payment_mode
        valid_modes = ['cash', 'online', 'cheque', 'card', 'bank_transfer']
        if payment_mode not in valid_modes:
            return Response({
                'error': f'Invalid payment_mode. Must be one of: {", ".join(valid_modes)}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update fee record
        fee_record.paid = True
        fee_record.paid_on = paid_on
        fee_record.payment_mode = payment_mode
        
        # Update notes if provided
        if notes:
            fee_record.notes = notes
        
        fee_record.save()
        
        logger.info(
            f"Fee marked as paid | Student: {fee_record.student.full_name} (ID: {fee_record.student.id}) | "
            f"Month: {fee_record.month}/{fee_record.year} | Amount: {fee_record.total_amount} | "
            f"Payment Mode: {payment_mode} | School: {fee_record.school.name} | By: {request.user.username}"
        )
        
        serializer = self.get_serializer(fee_record)
        return Response({
            'message': 'Fee marked as paid successfully',
            'fee_record': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'], url_path='my-fees')
    def my_fees(self, request):
        """
        GET /api/v1/school/fee-records/my-fees/
        
        Get fee records for the logged-in student.
        Only accessible by students.
        """
        if request.user.role != 'student' or not request.user.linked_student:
            return Response({
                'error': 'This endpoint is only accessible by students.'
            }, status=status.HTTP_403_FORBIDDEN)
        
        queryset = FeeRecord.objects.filter(
            student=request.user.linked_student
        ).select_related('school', 'student').order_by('-year', '-month')
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'count': queryset.count(),
            'results': serializer.data
        })
    
    @action(detail=False, methods=['post'], url_path='generate-monthly')
    def generate_monthly(self, request):
        """
        Generate fee records for all active students in a specific classroom for a specific month and year.
        URL: /fee-records/generate-monthly/

        Request Body:
        {
            "classroom_id": 1,
            "month": 11,
            "year": 2025,
            "academic_year": "2025-2026",
            "fee_components": {"tuition": 5000, "transport": 1000, "library": 500},
            "late_fee": 0,  # Optional
            "discount": 0,  # Optional
            "notes": ""  # Optional
        }
        
        Only accessible by School Admin and Superuser.
        """
        user = request.user
        
        # Check permission: Only School Admin or Superuser
        if not (user.is_superuser or user.role == 'school_admin'):
            logger.warning(f"User {user.username} with role {user.role} attempted to generate monthly fees")
            return Response(
                {'detail': 'You do not have permission to perform this action.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        logger.info(f"Generating monthly fee records - User: {user.username}")
        
        # Validate required fields
        classroom_id = request.data.get('classroom_id')
        month = request.data.get('month')
        year = request.data.get('year')
        academic_year = request.data.get('academic_year')
        fee_components = request.data.get('fee_components', {})
        
        if not all([classroom_id, month, year, academic_year, fee_components]):
            logger.warning("Missing required fields for fee generation")
            return Response(
                {'error': 'classroom_id, month, year, academic_year, and fee_components are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate month (1-12)
        try:
            month = int(month)
            year = int(year)
            classroom_id = int(classroom_id)
            if month < 1 or month > 12:
                raise ValueError
        except (ValueError, TypeError):
            logger.warning(f"Invalid month/year/classroom_id provided: {month}/{year}/{classroom_id}")
            return Response(
                {'error': 'Invalid month, year, or classroom_id. Month must be between 1 and 12.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validate fee_components is a dict
        if not isinstance(fee_components, dict):
            logger.warning(f"Invalid fee_components format: {fee_components}")
            return Response(
                {'error': 'fee_components must be a JSON object/dictionary.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Calculate total_amount from fee_components
        try:
            total_amount = sum(Decimal(str(v)) for v in fee_components.values())
        except (ValueError, TypeError, InvalidOperation):
            logger.warning(f"Invalid values in fee_components: {fee_components}")
            return Response(
                {'error': 'All values in fee_components must be valid numbers.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get school
        if user.is_superuser:
            school_id = request.data.get('school')
            if not school_id:
                logger.warning("Superuser did not provide school for fee generation")
                return Response(
                    {'error': 'school field is required for superuser.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            try:
                from school.models import School
                school = School.objects.get(id=school_id)
            except School.DoesNotExist:
                return Response(
                    {'error': 'School not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            school = user.school
        
        if not school:
            logger.error(f"User {user.username} has no associated school")
            return Response(
                {'error': 'No school associated with user.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get classroom
        try:
            from school.models import ClassRoom
            classroom = ClassRoom.objects.get(id=classroom_id, school=school)
        except ClassRoom.DoesNotExist:
            logger.warning(f"Classroom {classroom_id} not found for school {school.name}")
            return Response(
                {'error': 'Classroom not found or does not belong to your school.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Get all active students in the classroom
        from school.models import Student
        active_students = Student.objects.filter(
            school=school,
            classroom=classroom,
            enrollment_status='active'
        )
        
        if not active_students.exists():
            logger.warning(f"No active students found in classroom {classroom.name} for school {school.name}")
            return Response(
                {'error': f'No active students found in classroom {classroom.name}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get optional fields
        late_fee = Decimal(str(request.data.get('late_fee', 0)))
        discount = Decimal(str(request.data.get('discount', 0)))
        notes = request.data.get('notes', f"Auto-generated fee for {classroom.name} - {month}/{year}")
        
        # Generate fee records
        created_records = []
        skipped_records = []
        
        for student in active_students:
            # Check if fee record already exists
            existing_record = FeeRecord.objects.filter(
                school=school,
                student=student,
                month=month,
                year=year
            ).first()
            
            if existing_record:
                logger.info(
                    f"Fee record already exists for {student.full_name} - {month}/{year}, skipping"
                )
                skipped_records.append({
                    'student_id': student.id,
                    'student_name': student.full_name,
                    'admission_no': student.admission_no,
                    'reason': 'Record already exists'
                })
                continue
            
            # Create fee record
            fee_record = FeeRecord.objects.create(
                school=school,
                student=student,
                month=month,
                year=year,
                academic_year=academic_year,
                total_amount=total_amount,
                fee_components=fee_components,
                late_fee=late_fee,
                discount=discount,
                paid=False,
                notes=notes
            )
            
            # Calculate final amount
            final_amount = total_amount + late_fee - discount
            
            created_records.append({
                'id': fee_record.id,
                'student_id': student.id,
                'student_name': student.full_name,
                'admission_no': student.admission_no,
                'total_amount': str(total_amount),
                'final_amount': str(final_amount)
            })
            
            logger.info(
                f"Fee record created for {student.full_name} - Month: {month}/{year}, "
                f"Amount: {final_amount}"
            )
        
        logger.info(
            f"Monthly fee generation completed - School: {school.name}, Classroom: {classroom.name}, "
            f"Month: {month}/{year}, Created: {len(created_records)}, Skipped: {len(skipped_records)}"
        )
        security_logger.info(
            f"BULK_FEE_GENERATED - User: {user.username}, School: {school.name}, "
            f"Classroom: {classroom.name}, Month: {month}/{year}, Count: {len(created_records)}"
        )
        
        return Response({
            'message': f'Fee records generated successfully for {classroom.name} - {month}/{year}',
            'school': school.name,
            'classroom': classroom.name,
            'month': month,
            'year': year,
            'academic_year': academic_year,
            'created_count': len(created_records),
            'skipped_count': len(skipped_records),
            'created_records': created_records,
            'skipped_records': skipped_records
        }, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated, IsSubscriptionActive])
    def download_link(self, request, pk=None):
        """
        GET /api/v1/school/fee-records/{id}/download_link/
        
        Generate a shareable download link for the fee receipt.
        Returns a signed token that can be used to download the PDF without authentication.
        """
        fee_record = self.get_object()
        
        # Create signed token with fee record ID
        signer = Signer()
        token = signer.sign(f"fee_{fee_record.id}")
        
        # Generate download URL
        download_url = request.build_absolute_uri(
            f"/api/v1/school/fee-records/download/{token}/"
        )
        # Ensure HTTPS in production
        download_url = download_url.replace('http://', 'https://')
        
        logger.info(
            f"Download link generated | Fee ID: {fee_record.id} | "
            f"Student: {fee_record.student.full_name} | By: {request.user.username}"
        )
        
        return Response({
            'download_url': download_url,
            'token': token,
            'expires_in': '24 hours',
            'student_name': fee_record.student.full_name,
            'month': fee_record.month,
            'year': fee_record.year
        })

    @action(detail=False, methods=['get'], permission_classes=[AllowAny], url_path='download/(?P<token>[^/.]+)')
    def download_pdf(self, request, token=None):
        """
        GET /api/v1/school/fee-records/download/{token}/
        
        Download fee receipt PDF using a signed token (no authentication required).
        This endpoint redirects to the frontend download page.
        """
        try:
            # Verify and extract fee record ID from token
            signer = Signer()
            unsigned_value = signer.unsign(token)
            
            # Extract ID from "fee_{id}" format
            if not unsigned_value.startswith('fee_'):
                return HttpResponse('Invalid token format', status=400)
            
            fee_id = int(unsigned_value.split('_')[1])
            
            # Verify the fee record exists
            fee_record = FeeRecord.objects.select_related('student', 'school').get(id=fee_id)
            
            logger.info(
                f"Fee receipt download redirect | Fee ID: {fee_record.id} | "
                f"Student: {fee_record.student.full_name}"
            )
            
            # Redirect to frontend download page using FRONTEND_URL from settings
            frontend_url = f"{settings.FRONTEND_URL}/download/fee/{fee_id}?token={token}"
            
            return redirect(frontend_url)
            
        except (BadSignature, ValueError, FeeRecord.DoesNotExist) as e:
            logger.warning(f"Invalid download attempt | Token: {token[:20]}... | Error: {str(e)}")
            return HttpResponse('Invalid or expired link', status=400)
    
    @action(detail=False, methods=['get'], permission_classes=[AllowAny], url_path='data/(?P<token>[^/.]+)')
    def get_data_by_token(self, request, token=None):
        """
        GET /api/v1/school/fee-records/data/{token}/
        
        Get fee record data using a signed token (no authentication required).
        This is called by the frontend download page to fetch data.
        """
        try:
            # Verify and extract fee record ID from token
            signer = Signer()
            unsigned_value = signer.unsign(token)
            
            # Extract ID from "fee_{id}" format
            if not unsigned_value.startswith('fee_'):
                return Response({'error': 'Invalid token format'}, status=400)
            
            fee_id = int(unsigned_value.split('_')[1])
            fee_record = FeeRecord.objects.select_related('student', 'school', 'student__classroom').get(id=fee_id)
            
            logger.info(
                f"Fee data fetched via token | Fee ID: {fee_record.id} | "
                f"Student: {fee_record.student.full_name}"
            )
            
            # Return JSON with fee record data for PDF generation
            return Response({
                'id': fee_record.id,
                'student': {
                    'first_name': fee_record.student.first_name,
                    'last_name': fee_record.student.last_name,
                    'admission_no': fee_record.student.admission_no,
                    'classroom_name': fee_record.student.classroom.name if fee_record.student.classroom else '',
                    'parent_guardian_name': fee_record.student.parent_guardian_name
                },
                'school': {
                    'name': fee_record.school.name,
                    'email': fee_record.school.email or '',
                    'mobile': fee_record.school.mobile or '',
                    'logo_url': request.build_absolute_uri(fee_record.school.logo.url).replace('http://', 'https://') if fee_record.school.logo else None
                },
                'month': fee_record.month,
                'year': fee_record.year,
                'academic_year': fee_record.academic_year,
                'total_amount': str(fee_record.total_amount),
                'late_fee': str(fee_record.late_fee),
                'discount': str(fee_record.discount),
                'paid': fee_record.paid,
                'paid_on': fee_record.paid_on.isoformat() if fee_record.paid_on else None,
                'payment_mode': fee_record.payment_mode,
                'fee_components': fee_record.fee_components,
                'notes': fee_record.notes
            })
            
        except (BadSignature, ValueError, FeeRecord.DoesNotExist) as e:
            logger.warning(f"Invalid data fetch attempt | Token: {token[:20]}... | Error: {str(e)}")
            return Response({'error': 'Invalid or expired link'}, status=400)
