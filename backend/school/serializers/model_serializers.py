from rest_framework import serializers
from ..models import (
    School, ClassRoom, Student, Staff,
    FeeRecord, SalaryRecord, Attendance, SystemSettings,
    Guard, Visitor
)


class SchoolSerializer(serializers.ModelSerializer):
    """Serializer for School model"""
    is_subscription_active = serializers.BooleanField(read_only=True)
    days_until_expiry = serializers.IntegerField(read_only=True)
    logo_url = serializers.SerializerMethodField()
    
    class Meta:
        model = School
        fields = [
            'id', 'name', 'mobile', 'email', 'address', 'logo', 'logo_url',
            'subscription_start', 'subscription_end',
            'active', 'payment_amount', 'last_payment_date',
            'is_subscription_active', 'days_until_expiry',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_logo_url(self, obj):
        """Get the full URL for the logo"""
        if obj.logo:
            request = self.context.get('request')
            if request:
                url = request.build_absolute_uri(obj.logo.url)
                # Ensure HTTPS in production
                return url.replace('http://', 'https://')
            return obj.logo.url
        return None


class ClassRoomSerializer(serializers.ModelSerializer):
    """Serializer for ClassRoom model"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    students_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = ClassRoom
        fields = [
            'id', 'school', 'school_name', 'name', 'section',
            'students_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'school', 'created_at', 'updated_at']


class StudentSerializer(serializers.ModelSerializer):
    """Serializer for Student model"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    classroom_name = serializers.CharField(source='classroom.name', read_only=True)
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    has_user_account = serializers.BooleanField(read_only=True)
    profile_picture_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Student
        fields = [
            'id', 'school', 'school_name', 'classroom', 'classroom_name',
            'admission_no', 'roll_number', 'first_name', 'last_name', 'full_name',
            'dob', 'age', 'gender', 'mobile', 'address',
            'parent_guardian_name', 'parent_guardian_contact',
            'enrollment_status', 'total_amount', 'has_user_account',
            'profile_picture', 'profile_picture_url',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'school', 'created_at', 'updated_at']
    
    def validate(self, attrs):
        """Ensure at least one of admission_no or roll_number is provided"""
        # For partial updates (PATCH), we don't need to validate admission_no/roll_number if not provided
        # Only validate during creation or when these fields are being updated
        is_partial = self.partial if hasattr(self, 'partial') else False
        
        admission_no = attrs.get('admission_no')
        roll_number = attrs.get('roll_number')
        
        # During creation or full update, ensure at least one identifier exists
        if not is_partial and not self.instance:
            # Creation: check provided data
            if not admission_no and not roll_number:
                raise serializers.ValidationError({
                    'admission_no': 'Either Admission Number or Roll Number must be provided.',
                    'roll_number': 'Either Admission Number or Roll Number must be provided.'
                })
        elif not is_partial and self.instance:
            # Full update (PUT): ensure at least one identifier exists
            final_admission_no = admission_no if admission_no is not None else self.instance.admission_no
            final_roll_number = roll_number if roll_number is not None else self.instance.roll_number
            
            if not final_admission_no and not final_roll_number:
                raise serializers.ValidationError({
                    'admission_no': 'Either Admission Number or Roll Number must be provided.',
                    'roll_number': 'Either Admission Number or Roll Number must be provided.'
                })
        
        # Check admission_no uniqueness per school if provided
        if admission_no:
            school = attrs.get('school') or (self.instance.school if self.instance else None)
            if school:
                existing = Student.objects.filter(
                    school=school,
                    admission_no=admission_no
                )
                if self.instance:
                    existing = existing.exclude(pk=self.instance.pk)
                
                if existing.exists():
                    raise serializers.ValidationError({
                        'admission_no': 'A student with this admission number already exists in your school.'
                    })
        
        return attrs

    def validate_profile_picture(self, value):
        """Validate profile picture size (max 5MB)"""
        max_size = 5 * 1024 * 1024
        if value and getattr(value, 'size', 0) > max_size:
            raise serializers.ValidationError('Profile picture must be 5MB or smaller.')
        return value

    def get_profile_picture_url(self, obj):
        if obj.profile_picture:
            request = self.context.get('request')
            if request:
                url = request.build_absolute_uri(obj.profile_picture.url)
                return url.replace('http://', 'https://')
            return obj.profile_picture.url
        return None


class StaffSerializer(serializers.ModelSerializer):
    """Serializer for Staff model"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    years_of_service = serializers.IntegerField(read_only=True)
    has_user_account = serializers.BooleanField(read_only=True)
    profile_picture_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Staff
        fields = [
            'id', 'school', 'school_name', 'name', 'designation',
            'qualifications', 'mobile', 'joining_date', 'employment_status',
            'monthly_salary', 'total_amount', 'bank_account_no', 'bank_name', 'ifsc_code',
            'years_of_service', 'has_user_account', 'profile_picture', 'profile_picture_url',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'school', 'created_at', 'updated_at']

    def validate_profile_picture(self, value):
        """Validate profile picture size (max 5MB)"""
        max_size = 5 * 1024 * 1024
        if value and getattr(value, 'size', 0) > max_size:
            raise serializers.ValidationError('Profile picture must be 5MB or smaller.')
        return value

    def get_profile_picture_url(self, obj):
        if obj.profile_picture:
            request = self.context.get('request')
            if request:
                url = request.build_absolute_uri(obj.profile_picture.url)
                return url.replace('http://', 'https://')
            return obj.profile_picture.url
        return None


class GuardSerializer(serializers.ModelSerializer):
    """Serializer for Guard model"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    profile_picture_url = serializers.SerializerMethodField()
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)
    username = serializers.SerializerMethodField()

    class Meta:
        model = Guard
        fields = [
            'id', 'school', 'school_name', 'name', 'mobile', 'shift',
            'employee_id', 'profile_picture', 'profile_picture_url',
            'password', 'username',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'school', 'created_at', 'updated_at']

    def validate_profile_picture(self, value):
        max_size = 5 * 1024 * 1024
        if value and getattr(value, 'size', 0) > max_size:
            raise serializers.ValidationError('Profile picture must be 5MB or smaller.')
        return value

    def get_profile_picture_url(self, obj):
        if obj.profile_picture:
            request = self.context.get('request')
            if request:
                url = request.build_absolute_uri(obj.profile_picture.url)
                return url.replace('http://', 'https://')
            return obj.profile_picture.url
        return None
    
    def get_username(self, obj):
        """Get username from linked user account"""
        from ..models import User
        try:
            user = User.objects.get(linked_guard=obj)
            return user.username
        except User.DoesNotExist:
            return None


class VisitorSerializer(serializers.ModelSerializer):
    """Serializer for Visitor model"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    guard_name = serializers.CharField(source='guard.name', read_only=True, allow_null=True)

    class Meta:
        model = Visitor
        fields = [
            'id', 'school', 'school_name', 'guard', 'guard_name',
            'name', 'contact_no', 'purpose', 'id_proof', 'vehicle_no',
            'date', 'time_in', 'time_out', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'school', 'created_at', 'updated_at']

    def validate(self, attrs):
        # Ensure date is present for creation, but not for partial updates (check-in/check-out)
        if not self.partial and not attrs.get('date'):
            raise serializers.ValidationError({'date': 'Date is required for a visitor record.'})
        return attrs


class FeeRecordSerializer(serializers.ModelSerializer):
    """Serializer for FeeRecord model"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    school_email = serializers.CharField(source='school.email', read_only=True)
    school_mobile = serializers.CharField(source='school.mobile', read_only=True)
    school_logo_url = serializers.SerializerMethodField()
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_admission_no = serializers.CharField(
        source='student.admission_no',
        read_only=True
    )
    final_amount = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    is_overdue = serializers.BooleanField(read_only=True)
    month_display = serializers.CharField(source='get_month_display', read_only=True)
    
    def get_school_logo_url(self, obj):
        """Get school logo URL with HTTPS enforced"""
        if obj.school and obj.school.logo:
            request = self.context.get('request')
            if request:
                logo_url = request.build_absolute_uri(obj.school.logo.url)
                return logo_url.replace('http://', 'https://')
        return None
    
    class Meta:
        model = FeeRecord
        fields = [
            'id', 'school', 'school_name', 'school_email', 'school_mobile',
            'school_logo_url', 'student', 'student_name',
            'student_admission_no', 'month', 'month_display', 'year',
            'academic_year', 'fee_components', 'total_amount',
            'late_fee', 'discount', 'final_amount', 'paid', 'paid_on',
            'payment_mode', 'is_overdue', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'school', 'created_at', 'updated_at']


class SalaryRecordSerializer(serializers.ModelSerializer):
    """Serializer for SalaryRecord model"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    school_email = serializers.CharField(source='school.email', read_only=True)
    school_mobile = serializers.CharField(source='school.mobile', read_only=True)
    school_logo_url = serializers.SerializerMethodField()
    staff_name = serializers.CharField(source='staff.name', read_only=True)
    staff_designation = serializers.CharField(
        source='staff.designation',
        read_only=True
    )
    total_allowances = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    total_deductions = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    month_display = serializers.CharField(source='get_month_display', read_only=True)
    
    def get_school_logo_url(self, obj):
        """Get school logo URL with HTTPS enforced"""
        if obj.school and obj.school.logo:
            request = self.context.get('request')
            if request:
                logo_url = request.build_absolute_uri(obj.school.logo.url)
                return logo_url.replace('http://', 'https://')
        return None
    
    class Meta:
        model = SalaryRecord
        fields = [
            'id', 'school', 'school_name', 'school_email', 'school_mobile',
            'school_logo_url', 'staff', 'staff_name',
            'staff_designation', 'month', 'month_display', 'year',
            'base_salary', 'allowances', 'total_allowances',
            'deductions', 'total_deductions', 'bonuses', 'net_salary',
            'paid', 'paid_on', 'payment_mode', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'school', 'net_salary', 'created_at', 'updated_at']


class AttendanceSerializer(serializers.ModelSerializer):
    """Serializer for Attendance model - supports both staff and student attendance"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    
    # Staff fields
    staff_name = serializers.CharField(source='staff.name', read_only=True, allow_null=True)
    staff_designation = serializers.CharField(
        source='staff.designation',
        read_only=True,
        allow_null=True
    )
    
    # Student fields
    student_name = serializers.SerializerMethodField(read_only=True)
    student_admission_no = serializers.CharField(
        source='student.admission_no',
        read_only=True,
        allow_null=True
    )
    classroom_name = serializers.CharField(
        source='student.classroom.name',
        read_only=True,
        allow_null=True
    )
    
    # Common fields
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_present = serializers.BooleanField(read_only=True)
    is_overtime = serializers.BooleanField(read_only=True)
    is_staff_attendance = serializers.BooleanField(read_only=True)
    is_student_attendance = serializers.BooleanField(read_only=True)
    
    def get_student_name(self, obj):
        """Return full name of student"""
        if obj.student:
            return f"{obj.student.first_name} {obj.student.last_name}"
        return None
    
    class Meta:
        model = Attendance
        fields = [
            'id', 'school', 'school_name', 
            # Staff fields
            'staff', 'staff_name', 'staff_designation',
            # Student fields
            'student', 'student_name', 'student_admission_no', 'classroom_name',
            # Common fields
            'date', 'status', 'status_display',
            'hours_worked', 'is_present', 'is_overtime',
            'is_staff_attendance', 'is_student_attendance',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'school', 'created_at', 'updated_at']
    
    def validate(self, attrs):
        """Validate that either staff or student is provided, but not both"""
        staff = attrs.get('staff')
        student = attrs.get('student')
        
        if not staff and not student:
            raise serializers.ValidationError(
                "Either 'staff' or 'student' must be specified"
            )
        
        if staff and student:
            raise serializers.ValidationError(
                "Cannot specify both 'staff' and 'student'"
            )
        
        # Validate overtime only for staff
        if student and attrs.get('status') == 'overtime':
            raise serializers.ValidationError({
                'status': "Overtime status is only valid for staff attendance"
            })
        
        if student and attrs.get('hours_worked'):
            raise serializers.ValidationError({
                'hours_worked': "Hours worked is only applicable for staff attendance"
            })
        
        return attrs


class SystemSettingsSerializer(serializers.ModelSerializer):
    """Serializer for SystemSettings model"""
    payment_qr_code_url = serializers.SerializerMethodField()
    tutorial_video_url = serializers.SerializerMethodField()
    
    class Meta:
        model = SystemSettings
        fields = [
            'id', 'monthly_subscription_amount', 'trial_period_days',
            'payment_qr_code', 'payment_qr_code_url', 'payment_upi_id',
            'support_email', 'support_mobile', 'support_address',
            'tutorial_video', 'tutorial_video_url',
            'updated_at', 'updated_by'
        ]
        read_only_fields = ['id', 'updated_at', 'updated_by']
    
    def get_payment_qr_code_url(self, obj):
        """Get the full URL for payment QR code"""
        if obj.payment_qr_code:
            request = self.context.get('request')
            if request:
                url = request.build_absolute_uri(obj.payment_qr_code.url)
                # Ensure HTTPS in production
                return url.replace('http://', 'https://')
            return obj.payment_qr_code.url
        return None
    
    def get_tutorial_video_url(self, obj):
        """Get the full URL for tutorial video"""
        if obj.tutorial_video:
            request = self.context.get('request')
            if request:
                url = request.build_absolute_uri(obj.tutorial_video.url)
                # Ensure HTTPS in production
                return url.replace('http://', 'https://')
            return obj.tutorial_video.url
        return None
