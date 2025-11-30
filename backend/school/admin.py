from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import (
    School, User, ClassRoom, Student, Staff, 
    FeeRecord, SalaryRecord, Attendance, SystemSettings
)
from .models import Guard, Visitor


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'mobile', 'active_status', 'subscription_status',
        'subscription_end', 'last_payment_date', 'created_at'
    ]
    list_filter = ['active', 'created_at', 'subscription_end']
    search_fields = ['name', 'mobile']
    readonly_fields = ['created_at', 'updated_at', 'days_until_expiry']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'mobile')
        }),
        ('Subscription Details', {
            'fields': ('active', 'subscription_start', 'subscription_end', 'days_until_expiry')
        }),
        ('Payment Information', {
            'fields': ('payment_amount', 'last_payment_date')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def active_status(self, obj):
        if obj.active:
            return format_html('<span style="color: green;">●</span> Active')
        return format_html('<span style="color: red;">●</span> Inactive')
    active_status.short_description = 'Status'
    
    def subscription_status(self, obj):
        if obj.is_subscription_active:
            return format_html('<span style="color: green;">✓ Valid</span>')
        return format_html('<span style="color: red;">✗ Expired</span>')
    subscription_status.short_description = 'Subscription'
    
    actions = ['activate_subscription', 'deactivate_subscription']
    
    def activate_subscription(self, request, queryset):
        queryset.update(active=True)
        self.message_user(request, f"{queryset.count()} schools activated successfully.")
    activate_subscription.short_description = "Activate selected schools"
    
    def deactivate_subscription(self, request, queryset):
        queryset.update(active=False)
        self.message_user(request, f"{queryset.count()} schools deactivated successfully.")
    deactivate_subscription.short_description = "Deactivate selected schools"


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = [
        'username', 'email', 'role', 'school', 
        'is_active', 'subscription_status', 'date_joined'
    ]
    list_filter = ['role', 'is_active', 'is_superuser', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Role & School', {'fields': ('role', 'school', 'linked_staff', 'linked_student', 'linked_guard')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'password1', 'password2', 'role', 'school'),
        }),
    )
    
    def subscription_status(self, obj):
        if obj.has_active_subscription:
            return format_html('<span style="color: green;">✓ Active</span>')
        return format_html('<span style="color: red;">✗ Expired</span>')
    subscription_status.short_description = 'Subscription'


@admin.register(ClassRoom)
class ClassRoomAdmin(admin.ModelAdmin):
    list_display = ['name', 'section', 'school', 'student_count', 'created_at']
    list_filter = ['school', 'created_at']
    search_fields = ['name', 'section', 'school__name']
    readonly_fields = ['created_at', 'updated_at', 'student_count']
    
    fieldsets = (
        ('Class Information', {
            'fields': ('school', 'name', 'section')
        }),
        ('Statistics', {
            'fields': ('student_count',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = [
        'admission_no', 'full_name', 'classroom', 'school',
        'enrollment_status', 'mobile', 'created_at'
    ]
    list_filter = ['enrollment_status', 'gender', 'school', 'classroom', 'created_at']
    search_fields = [
        'admission_no', 'first_name', 'last_name', 
        'mobile', 'parent_guardian_name'
    ]
    readonly_fields = ['created_at', 'updated_at', 'age', 'full_name']
    
    fieldsets = (
        ('School Information', {
            'fields': ('school', 'classroom', 'admission_no', 'enrollment_status')
        }),
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'full_name', 'dob', 'age', 'gender')
        }),
        ('Contact Information', {
            'fields': ('mobile', 'address')
        }),
        ('Parent/Guardian Information', {
            'fields': ('parent_guardian_name', 'parent_guardian_contact')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def full_name(self, obj):
        return obj.full_name
    full_name.short_description = 'Full Name'


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'designation', 'school', 'employment_status',
        'monthly_salary', 'joining_date', 'created_at'
    ]
    list_filter = ['employment_status', 'school', 'designation', 'joining_date']
    search_fields = ['name', 'designation', 'mobile', 'school__name']
    readonly_fields = ['created_at', 'updated_at', 'years_of_service']
    
    fieldsets = (
        ('School Information', {
            'fields': ('school', 'employment_status')
        }),
        ('Personal Information', {
            'fields': ('name', 'designation', 'qualifications', 'mobile')
        }),
        ('Employment Details', {
            'fields': ('joining_date', 'years_of_service', 'monthly_salary')
        }),
        ('Bank Details', {
            'fields': ('bank_account_no', 'bank_name', 'ifsc_code')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Guard)
class GuardAdmin(admin.ModelAdmin):
    list_display = ['name', 'school', 'shift', 'mobile', 'created_at']
    list_filter = ['school', 'shift', 'created_at']
    search_fields = ['name', 'mobile', 'employee_id']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('School', {'fields': ('school',)}),
        ('Personal', {'fields': ('name', 'mobile', 'profile_picture', 'employee_id')}),
        ('Shift', {'fields': ('shift',)}),
        ('Metadata', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)})
    )


@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ['name', 'school', 'guard', 'date', 'time_in', 'time_out']
    list_filter = ['school', 'date', 'guard']
    search_fields = ['name', 'contact_no', 'purpose', 'vehicle_no']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Basic', {'fields': ('school', 'guard', 'name', 'contact_no', 'date')}),
        ('Visit', {'fields': ('purpose', 'id_proof', 'vehicle_no', 'time_in', 'time_out', 'notes')}),
        ('Metadata', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)})
    )


@admin.register(FeeRecord)
class FeeRecordAdmin(admin.ModelAdmin):
    list_display = [
        'student', 'month_year', 'total_amount', 'final_amount',
        'paid_status', 'paid_on', 'payment_mode', 'school'
    ]
    list_filter = ['paid', 'month', 'year', 'payment_mode', 'school', 'created_at']
    search_fields = [
        'student__first_name', 'student__last_name', 
        'student__admission_no', 'academic_year'
    ]
    readonly_fields = ['created_at', 'updated_at', 'final_amount', 'is_overdue']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('school', 'student', 'month', 'year', 'academic_year')
        }),
        ('Fee Details', {
            'fields': ('fee_components', 'total_amount', 'late_fee', 'discount', 'final_amount')
        }),
        ('Payment Information', {
            'fields': ('paid', 'paid_on', 'payment_mode', 'is_overdue')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def month_year(self, obj):
        month_name = dict(FeeRecord.MONTH_CHOICES).get(obj.month, obj.month)
        return f"{month_name} {obj.year}"
    month_year.short_description = 'Period'
    
    def paid_status(self, obj):
        if obj.paid:
            return format_html('<span style="color: green;">✓ Paid</span>')
        elif obj.is_overdue:
            return format_html('<span style="color: red;">✗ Overdue</span>')
        return format_html('<span style="color: orange;">⊙ Pending</span>')
    paid_status.short_description = 'Status'


@admin.register(SalaryRecord)
class SalaryRecordAdmin(admin.ModelAdmin):
    list_display = [
        'staff', 'month_year', 'base_salary', 'total_allowances_display',
        'total_deductions_display', 'net_salary', 'paid_status', 'school'
    ]
    list_filter = ['paid', 'month', 'year', 'payment_mode', 'school', 'created_at']
    search_fields = ['staff__name', 'staff__designation', 'notes']
    readonly_fields = [
        'created_at', 'updated_at', 'net_salary',
        'total_allowances', 'total_deductions'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('school', 'staff', 'month', 'year')
        }),
        ('Salary Components', {
            'fields': (
                'base_salary', 'allowances', 'total_allowances',
                'deductions', 'total_deductions', 'bonuses', 'net_salary'
            )
        }),
        ('Payment Information', {
            'fields': ('paid', 'paid_on', 'payment_mode')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def month_year(self, obj):
        month_name = dict(SalaryRecord.MONTH_CHOICES).get(obj.month, obj.month)
        return f"{month_name} {obj.year}"
    month_year.short_description = 'Period'
    
    def paid_status(self, obj):
        if obj.paid:
            return format_html('<span style="color: green;">✓ Paid</span>')
        return format_html('<span style="color: orange;">⊙ Pending</span>')
    paid_status.short_description = 'Status'
    
    def total_allowances_display(self, obj):
        return f"₹{obj.total_allowances:,.2f}"
    total_allowances_display.short_description = 'Allowances'
    
    def total_deductions_display(self, obj):
        return f"₹{obj.total_deductions:,.2f}"
    total_deductions_display.short_description = 'Deductions'


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = [
        'staff', 'date', 'status_display', 'hours_worked',
        'school', 'created_at'
    ]
    list_filter = ['status', 'date', 'school', 'created_at']
    search_fields = ['staff__name', 'staff__designation', 'notes']
    readonly_fields = ['created_at', 'updated_at', 'is_overtime', 'is_present']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('school', 'staff', 'date')
        }),
        ('Attendance Details', {
            'fields': ('status', 'hours_worked', 'is_present', 'is_overtime')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def status_display(self, obj):
        colors = {
            'present': 'green',
            'absent': 'red',
            'leave': 'orange',
            'half_day': 'blue',
            'overtime': 'purple'
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="color: {};">● {}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Status'


@admin.register(SystemSettings)
class SystemSettingsAdmin(admin.ModelAdmin):
    list_display = [
        'monthly_subscription_amount', 'trial_period_days',
        'support_email', 'support_mobile', 'updated_at', 'updated_by'
    ]
    readonly_fields = ['updated_at', 'updated_by']
    
    fieldsets = (
        ('Subscription Settings', {
            'fields': ('monthly_subscription_amount', 'trial_period_days')
        }),
        ('Payment Settings', {
            'fields': ('payment_qr_code', 'payment_upi_id')
        }),
        ('Contact Information', {
            'fields': ('support_email', 'support_mobile', 'support_address')
        }),
        ('Media', {
            'fields': ('tutorial_video',)
        }),
        ('Metadata', {
            'fields': ('updated_at', 'updated_by'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        # Only allow one instance
        return not SystemSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Don't allow deletion
        return False
    
    def save_model(self, request, obj, form, change):
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)
