from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages  # ADD THIS IMPORT
import base64

from .models import Scenario, ScenarioSession
from tasks.utils import generate_image

@login_required
def list_scenarios(request):
    """Show all active scenarios"""
    scenarios = Scenario.objects.filter(is_active=True)
    return render(request, 'scenarios/list.html', {'scenarios': scenarios})

@login_required
def start_scenario(request, scenario_id):
    """Start a new scenario session"""
    scenario = get_object_or_404(Scenario, id=scenario_id)
    
    # Create session
    session = ScenarioSession.objects.create(
        user=request.user,
        scenario=scenario
    )
    
    messages.success(request, f"Started '{scenario.name}' scenario!")
    return redirect('scenarios:session', session_id=session.id)

@login_required
def scenario_session(request, session_id):
    """Show scenario session"""
    session = get_object_or_404(ScenarioSession, id=session_id, user=request.user)
    return render(request, 'scenarios/session.html', {'session': session})

@login_required
def generate_step(request, session_id):
    """Generate image for current step"""
    session = get_object_or_404(ScenarioSession, id=session_id, user=request.user)
    
    # Check if done
    if session.is_done():
        messages.info(request, "Scenario already completed!")
        return redirect('scenarios:session', session_id=session.id)
    
    # Get current prompt
    prompts = session.scenario.get_prompts()
    current_prompt = prompts[session.current_step]
    
    try:
        # Generate image using existing utility
        image_bytes = generate_image(current_prompt)
        
        # Convert to base64
        image_base64 = base64.b64encode(image_bytes.getvalue()).decode('utf-8')
        
        # Save to session
        session.images.append(image_base64)
        session.current_step += 1
        
        # Update status
        if session.is_done():
            session.status = 'completed'
        
        session.save()
        
        # Success message
        if session.is_done():
            messages.success(request, f"✅ Scenario '{session.scenario.name}' completed!")
        else:
            messages.success(request, f"✅ Step {session.current_step} generated!")
        
    except Exception as e:
        # FIXED: Use messages instead of error.html template
        messages.error(request, f"❌ Error generating image: {str(e)}")
    
    # Always redirect back to session page
    return redirect('scenarios:session', session_id=session.id)