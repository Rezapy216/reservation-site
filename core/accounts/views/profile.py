from django.views.generic.base import TemplateView

class ProfileView(TemplateView):
    template_name = 'accounts/profile.html'
    

class MyBookingsView(TemplateView):
    template_name = 'accounts/my_bookings.html'
    

class MyRoomsView(TemplateView):
    template_name = 'accounts/my_rooms.html'