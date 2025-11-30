from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from ..models import User, School


class SchoolRegistrationSerializer(serializers.Serializer):
    """
    Serializer for school registration.
    Creates both School and school_admin User.
    School starts as inactive (no trial period).
    """
    # School fields
    school_name = serializers.CharField(max_length=255)
    school_mobile = serializers.CharField(max_length=15)
    email = serializers.EmailField(required=False, allow_blank=True)
    address = serializers.CharField(required=False, allow_blank=True)
    logo = serializers.ImageField(required=False, allow_null=True)
    
    # Admin user fields
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )
    password_confirm = serializers.CharField(write_only=True)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    
    def validate(self, attrs):
        # Check password match
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': 'Passwords do not match.'
            })
        
        # Check if school name already exists
        if School.objects.filter(name=attrs['school_name']).exists():
            raise serializers.ValidationError({
                'school_name': 'A school with this name already exists.'
            })
        
        # Check if username already exists
        if User.objects.filter(username=attrs['username']).exists():
            raise serializers.ValidationError({
                'username': 'A user with this username already exists.'
            })
        
        return attrs
    
    def create(self, validated_data):
        from django.utils import timezone
        from datetime import timedelta
        
        # Remove password_confirm
        validated_data.pop('password_confirm')
        
        # Extract school-specific fields
        school_name = validated_data.pop('school_name')
        school_mobile = validated_data.pop('school_mobile')
        school_email = validated_data.pop('email', None)
        school_address = validated_data.pop('address', None)
        school_logo = validated_data.pop('logo', None)
        
        # Create school with 7-day trial period
        # Use .date() to get date object instead of datetime
        today = timezone.now().date()
        trial_end = today + timedelta(days=7)
        
        school = School.objects.create(
            name=school_name,
            mobile=school_mobile,
            email=school_email,
            address=school_address,
            logo=school_logo,
            active=True,  # Active during trial
            subscription_start=today,
            subscription_end=trial_end
        )
        
        # Create school_admin user
        user = User.objects.create_user(
            username=validated_data['username'],
            email=school_email or '',
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            school=school,
            role='school_admin'
        )
        
        return {
            'user': user,
            'school': school
        }


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    Returns JWT tokens and user data based on role.
    """
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')
        
        if not username or not password:
            raise serializers.ValidationError(
                'Both username and password are required.'
            )
        
        # Authenticate user
        user = authenticate(username=username, password=password)
        
        if not user:
            raise serializers.ValidationError(
                'Invalid username or password.'
            )
        
        if not user.is_active:
            raise serializers.ValidationError(
                'This account has been disabled.'
            )
        
        # Note: Subscription check removed to allow login even when expired.
        # Frontend will show subscription expired overlay on dashboard.
        
        attrs['user'] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model.
    Returns user data based on role.
    """
    school_name = serializers.CharField(source='school.name', read_only=True)
    school_id = serializers.IntegerField(source='school.id', read_only=True)
    school_logo_url = serializers.SerializerMethodField(read_only=True)
    subscription_active = serializers.BooleanField(
        source='has_active_subscription',
        read_only=True
    )
    
    def get_school_logo_url(self, obj):
        """Return the absolute URL of the school logo"""
        if obj.school and obj.school.logo:
            request = self.context.get('request')
            if request:
                url = request.build_absolute_uri(obj.school.logo.url)
                # Ensure HTTPS in production
                return url.replace('http://', 'https://')
        return None
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'school_id', 'school_name', 'school_email', 'school_mobile', 'school_logo_url', 'subscription_active',
            'is_active', 'date_joined'
        ]
        read_only_fields = [
            'id', 'role', 'school_id', 'school_name', 'school_email', 'school_mobile', 'school_logo_url',
            'subscription_active', 'date_joined'
        ]


class UserDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for User with linked staff/student info.
    """
    school_name = serializers.CharField(source='school.name', read_only=True)
    school_id = serializers.IntegerField(source='school.id', read_only=True)
    school_email = serializers.CharField(source='school.email', read_only=True)
    school_mobile = serializers.CharField(source='school.mobile', read_only=True)
    school_logo_url = serializers.SerializerMethodField(read_only=True)
    subscription_active = serializers.BooleanField(
        source='has_active_subscription',
        read_only=True
    )
    linked_staff_id = serializers.IntegerField(
        source='linked_staff.id',
        read_only=True,
        allow_null=True
    )
    linked_student_id = serializers.IntegerField(
        source='linked_student.id',
        read_only=True,
        allow_null=True
    )
    
    def get_school_logo_url(self, obj):
        """Return the absolute URL of the school logo"""
        if obj.school and obj.school.logo:
            request = self.context.get('request')
            if request:
                url = request.build_absolute_uri(obj.school.logo.url)
                # Ensure HTTPS in production
                return url.replace('http://', 'https://')
        return None
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'school_id', 'school_name', 'school_email', 'school_mobile', 'school_logo_url', 'subscription_active',
            'linked_staff_id', 'linked_student_id',
            'is_active', 'date_joined', 'last_login'
        ]
        read_only_fields = fields
