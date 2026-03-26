from .models import AuditLog

def log_activity(request, action, model_name, record_id=None):

    ip = request.META.get('REMOTE_ADDR')

    AuditLog.objects.create(

        user=request.user,
        action=action,
        model_name=model_name,
        record_id=record_id,
        ip_address=ip

    )