#!/usr/bin/env python
"""
Script to fix assignment scores that are not properly reflected in the admin panel.
Run this script to ensure all assignment scores are consistent with MCQ answers.
"""

import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'assignment_platform.settings')
django.setup()

from assignments.models import Assignment, MCQAnswer
from django.db import transaction

def fix_assignment_scores():
    print("Starting assignment score fix...")
    
    fixed_count = 0
    total_assignments = Assignment.objects.count()
    
    print(f"Found {total_assignments} assignments to check...")
    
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
                
                print(f"Fixing {assignment.student.name} ({assignment.student.email}):")
                print(f"  Old scores - AI/ML: {assignment.aiml_score}, FullStack: {assignment.fullstack_score}, Logic: {assignment.logic_score}")
                
                # Update scores
                assignment.aiml_score = new_aiml_score
                assignment.fullstack_score = new_fullstack_score
                assignment.logic_score = new_logic_score
                
                # Save will automatically recalculate total_score
                assignment.save()
                
                print(f"  New scores - AI/ML: {assignment.aiml_score}, FullStack: {assignment.fullstack_score}, Logic: {assignment.logic_score}")
                print(f"  Total score: {assignment.total_score}/200")
                
                fixed_count += 1
            else:
                print(f"✓ {assignment.student.name} - scores are consistent")
    
    print(f"\nCompleted! Fixed {fixed_count} out of {total_assignments} assignments")
    
    if fixed_count > 0:
        print("\nThe assignment scores have been updated in the database.")
        print("Please refresh the admin panel to see the updated scores.")
    else:
        print("\nAll assignment scores were already consistent.")

if __name__ == "__main__":
    fix_assignment_scores()