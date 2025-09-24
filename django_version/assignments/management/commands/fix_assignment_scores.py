from django.core.management.base import BaseCommand
from assignments.models import Assignment, MCQAnswer
from django.db import transaction

class Command(BaseCommand):
    help = 'Fix assignment scores that are not properly reflected in the admin panel'

    def handle(self, *args, **options):
        self.stdout.write('Starting assignment score fix...')
        
        fixed_count = 0
        total_assignments = Assignment.objects.count()
        
        with transaction.atomic():
            for assignment in Assignment.objects.all():
                # Recalculate scores from MCQ answers
                aiml_correct = MCQAnswer.objects.filter(
                    assignment=assignment, 
                    section='homepage', 
                    is_correct=True
                ).count()
                
                fullstack_correct = MCQAnswer.objects.filter(
                    assignment=assignment, 
                    section='coding-theory', 
                    is_correct=True
                ).count()
                
                logic_correct = MCQAnswer.objects.filter(
                    assignment=assignment, 
                    section='logic-reasoning', 
                    is_correct=True
                ).count()
                
                # Calculate new scores
                new_aiml_score = aiml_correct * 2  # 2 marks per correct answer
                new_fullstack_score = fullstack_correct * 2
                new_logic_score = logic_correct * 2
                
                # Check if scores need updating
                if (assignment.aiml_score != new_aiml_score or 
                    assignment.fullstack_score != new_fullstack_score or 
                    assignment.logic_score != new_logic_score):
                    
                    # Update scores
                    assignment.aiml_score = new_aiml_score
                    assignment.fullstack_score = new_fullstack_score
                    assignment.logic_score = new_logic_score
                    
                    # Recalculate total score
                    assignment.calculate_final_score()
                    assignment.save()
                    
                    fixed_count += 1
                    
                    self.stdout.write(
                        f'Fixed {assignment.student.name}: '
                        f'AI/ML: {new_aiml_score}, '
                        f'FullStack: {new_fullstack_score}, '
                        f'Logic: {new_logic_score}, '
                        f'Total: {assignment.total_score}'
                    )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully fixed {fixed_count} out of {total_assignments} assignments'
            )
        )