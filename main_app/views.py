from django.shortcuts import render, redirect
from django.contrib import messages
from .models import ContactMessage
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import ContactMessage, Appointment


def logout_view(request):
   logout(request)
   messages.success(request, "Logged out successfully!")
   return redirect('login')

def book_appointment(request):
    if request.method == "POST":
        doc = request.POST.get('doctor_name')
        dt = request.POST.get('date')
        tm = request.POST.get('time')
    Appointment.objects.create(
            user=request.user,doctor_name=doc,appointment_date=dt,appointment_time=tm)
    messages.success(request, "✅ Your appointment has been successfully booked!")
    return redirect('doctor_list')

def about_view(request):
    return render(request, 'about.html')

def home_view(request):
    return render(request, 'dashboard.html')

def doctor_list_view(request):
    return render(request, 'login successfull doctor.html')

def register_view(request):
    if request.method == "POST":
        u_name = request.POST.get('username')
        u_pass = request.POST.get('password')
        u_email = request.POST.get('email')

        # Created new user
        if User.objects.filter(username=u_name).exists():
            messages.error(request, "Sorry,username already exists!")
        else:
            user = User.objects.create_user(username=u_name, password=u_pass, email=u_email)
            user.save()
            messages.success(request, "Registration successful!.")
            return redirect('login')

    return render(request, 'registration.html')

def login_view(request):
    if request.method == "POST":
        u_name = request.POST.get('username')
        u_pass = request.POST.get('password')

        user = authenticate(request, username=u_name, password=u_pass)

        if user is not None:
            login(request, user)
            return redirect('doctor_list') # Login hone ke baad home page par bhej do
        else:
            messages.error(request, "Wrong ID or Password!")

    return render(request, 'login.html')

def my_bookings_view(request):
    if request.user.is_authenticated:
        # Sirf login kiye hue user ki appointments filter karna
        user_appointments = Appointment.objects.filter(user=request.user).order_by('-booked_at')
        return render(request, 'my_bookings.html', {'appointments': user_appointments})
    else:
        messages.error(request, "Please login to see your bookings.")
        return redirect('login')

def cancel_appointment(request, appointment_id):
    if request.user.is_authenticated:
        # Appointment ko dhundna aur check karna ki wo current user ki hi hai
        appointment = Appointment.objects.filter(id=appointment_id, user=request.user).first()
        
        if appointment:
            appointment.delete()
            messages.success(request, "❌ Appointment cancelled successfully.")
        else:
            messages.error(request, "Error: Appointment not found.")
            
        return redirect('my_bookings')
    else:
        return redirect('login')

def contact_view(request):
    if request.method == "POST":
        # HTML ke 'name' attribute se data nikalna
        v_name = request.POST.get('name')
        v_email = request.POST.get('email')
        v_message = request.POST.get('message')

        # Terminal mein check karne ke liye (Debugging)
        print(f"DEBUG: Received {v_name}, {v_email}, {v_message}")

        # Database mein save karna
        if v_name and v_email: # Basic check taaki khali data save na ho
            ContactMessage.objects.create(
                name=v_name, 
                email=v_email, 
                message=v_message
            )
            messages.success(request, "Your message has been saved. Thank you!") 
            return redirect('contact')
        
    return render(request, 'contact us.html')
