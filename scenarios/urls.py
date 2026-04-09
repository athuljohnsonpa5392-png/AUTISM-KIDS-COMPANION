from django.urls import path
from . import views

app_name = 'scenarios'

urlpatterns = [
    path('', views.list_scenarios, name='list'),
    path('<int:scenario_id>/start/', views.start_scenario, name='start'),
    path('session/<int:session_id>/', views.scenario_session, name='session'),
    path('session/<int:session_id>/generate/', views.generate_step, name='generate_step'),
]