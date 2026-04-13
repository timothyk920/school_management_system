from flask_mail import Mail, Message
from flask import current_app
import threading

mail = Mail()

def send_async_email(app, msg):
    with app.app_context():
        mail.send(msg)

def send_notification(app, parent_email, child_name, status, timestamp, admin_email='admin@school.com'):
    """Send email notification for entry/exit"""
    try:
        subject = f"School Security Alert: {child_name} - {status}"
        
        if status.lower() == 'entry':
            body = f"""
            Dear Parent/Guardian,
            
            This is to notify you that {child_name} has ARRIVED at school.
            
            Child Name: {child_name}
            Status: Arrived
            Date & Time: {timestamp}
            
            This is an automated message from the School Security Management System.
            """
        else:
            body = f"""
            Dear Parent/Guardian,
            
            This is to notify you that {child_name} has LEFT the school premises.
            
            Child Name: {child_name}
            Status: Departed
            Date & Time: {timestamp}
            
            This is an automated message from the School Security Management System.
            """
        
        # Send to parent
        msg_parent = Message(subject, recipients=[parent_email])
        msg_parent.body = body
        send_async_email(app, msg_parent)
        
        # Send to admin
        msg_admin = Message(subject, recipients=[admin_email])
        msg_admin.body = f"Notification sent to parent: {parent_email}\n\n{body}"
        send_async_email(app, msg_admin)
        
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False