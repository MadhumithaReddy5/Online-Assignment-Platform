from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import MCQAnswer, Assignment

@receiver([post_save, post_delete], sender=MCQAnswer)
def update_assignment_scores(sender, instance, **kwargs):
    """
    Automatically update assignment scores when MCQ answers are modified.
    This ensures scores are always in sync with the actual answers.
    """
    try:
        assignment = instance.assignment
        
        # Recalculate scores based on correct MCQ answers
        aiml_correct = MCQAnswer.objects.filter(
            assignment=assignment, section='homepage', is_correct=True
        ).count()
        
        fullstack_correct = MCQAnswer.objects.filter(
            assignment=assignment, section='coding-theory', is_correct=True
        ).count()
        
        logic_correct = MCQAnswer.objects.filter(
            assignment=assignment, section='logic-reasoning', is_correct=True
        ).count()
        
        # Update assignment scores
        assignment.aiml_score = aiml_correct * 2
        assignment.fullstack_score = fullstack_correct * 2
        assignment.logic_score = logic_correct * 2
        
        # Save will automatically recalculate total_score and is_passed
        assignment.save()
        
    except Exception as e:
        # Log error but don't break the flow
        print(f"Error updating assignment scores: {str(e)}")