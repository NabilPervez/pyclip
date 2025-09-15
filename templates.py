"""
Template management for PyClip
Handles predefined clipboard entries for quick reuse
"""

import json
import os
from datetime import datetime


class TemplateManager:
    def __init__(self, data_file="templates.json"):
        self.data_file = data_file
        self.templates = []
        self.load_templates()
    
    def load_templates(self):
        """Load templates from file"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.templates = json.load(f)
            else:
                # Create default templates
                self.create_default_templates()
                self.save_templates()
        except Exception as e:
            print(f"Error loading templates: {e}")
            self.create_default_templates()
    
    def save_templates(self):
        """Save templates to file"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.templates, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving templates: {e}")
    
    def create_default_templates(self):
        """Create default template entries"""
        self.templates = [
            {
                "id": "email_signature",
                "name": "Email Signature",
                "content": "Best regards,\n[Your Name]\n[Your Title]\n[Company Name]\n[Phone] | [Email]",
                "category": "Email",
                "created": datetime.now().isoformat()
            },
            {
                "id": "lorem_ipsum",
                "name": "Lorem Ipsum",
                "content": "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua.",
                "category": "Text",
                "created": datetime.now().isoformat()
            },
            {
                "id": "python_function",
                "name": "Python Function Template",
                "content": "def function_name(param1, param2):\n    \"\"\"\n    Description of the function\n    \n    Args:\n        param1: Description\n        param2: Description\n    \n    Returns:\n        Description of return value\n    \"\"\"\n    # Implementation here\n    return result",
                "category": "Code",
                "created": datetime.now().isoformat()
            },
            {
                "id": "html_boilerplate",
                "name": "HTML5 Boilerplate",
                "content": "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n    <meta charset=\"UTF-8\">\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n    <title>Document</title>\n</head>\n<body>\n    \n</body>\n</html>",
                "category": "Code",
                "created": datetime.now().isoformat()
            },
            {
                "id": "meeting_notes",
                "name": "Meeting Notes Template",
                "content": "# Meeting Notes - [Date]\n\n## Attendees\n- \n\n## Agenda\n1. \n\n## Discussion Points\n- \n\n## Action Items\n- [ ] \n\n## Next Steps\n- ",
                "category": "Documentation",
                "created": datetime.now().isoformat()
            }
        ]
    
    def add_template(self, name, content, category="General"):
        """Add a new template"""
        template_id = name.lower().replace(' ', '_').replace('-', '_')
        
        # Check if template already exists
        for template in self.templates:
            if template['id'] == template_id:
                return False, "Template with this name already exists"
        
        new_template = {
            "id": template_id,
            "name": name,
            "content": content,
            "category": category,
            "created": datetime.now().isoformat(),
            "usage_count": 0
        }
        
        self.templates.append(new_template)
        self.save_templates()
        return True, "Template added successfully"
    
    def update_template(self, template_id, name=None, content=None, category=None):
        """Update an existing template"""
        for template in self.templates:
            if template['id'] == template_id:
                if name:
                    template['name'] = name
                if content:
                    template['content'] = content
                if category:
                    template['category'] = category
                template['modified'] = datetime.now().isoformat()
                self.save_templates()
                return True, "Template updated successfully"
        
        return False, "Template not found"
    
    def delete_template(self, template_id):
        """Delete a template"""
        for i, template in enumerate(self.templates):
            if template['id'] == template_id:
                del self.templates[i]
                self.save_templates()
                return True, "Template deleted successfully"
        
        return False, "Template not found"
    
    def get_template(self, template_id):
        """Get a specific template"""
        for template in self.templates:
            if template['id'] == template_id:
                return template
        return None
    
    def get_templates_by_category(self, category):
        """Get templates by category"""
        return [t for t in self.templates if t.get('category', 'General') == category]
    
    def get_all_categories(self):
        """Get all unique categories"""
        categories = set()
        for template in self.templates:
            categories.add(template.get('category', 'General'))
        return sorted(list(categories))
    
    def increment_usage(self, template_id):
        """Increment usage count for a template"""
        for template in self.templates:
            if template['id'] == template_id:
                template['usage_count'] = template.get('usage_count', 0) + 1
                self.save_templates()
                break
    
    def get_popular_templates(self, limit=5):
        """Get most used templates"""
        sorted_templates = sorted(self.templates, 
                                key=lambda x: x.get('usage_count', 0), 
                                reverse=True)
        return sorted_templates[:limit]
    
    def search_templates(self, query):
        """Search templates by name or content"""
        query = query.lower()
        results = []
        
        for template in self.templates:
            if (query in template['name'].lower() or 
                query in template['content'].lower() or
                query in template.get('category', '').lower()):
                results.append(template)
        
        return results
