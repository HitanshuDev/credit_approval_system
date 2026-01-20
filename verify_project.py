#!/usr/bin/env python
"""
Verification script for Credit Approval System
Checks project structure, dependencies, and configuration
"""

import os
import sys
import json
from pathlib import Path


class ProjectVerifier:
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.errors = []
        self.warnings = []
        self.success = []

    def verify_structure(self):
        """Verify project structure"""
        print("🔍 Checking Project Structure...")
        
        required_dirs = [
            'core',
            'credit_system',
            'data',
        ]
        
        for dir_name in required_dirs:
            if (self.project_root / dir_name).exists():
                self.success.append(f"✓ Directory '{dir_name}' exists")
            else:
                self.errors.append(f"✗ Directory '{dir_name}' missing")
    
    def verify_files(self):
        """Verify essential files exist"""
        print("📄 Checking Essential Files...")
        
        required_files = {
            'Core Configuration': [
                'manage.py',
                'requirements.txt',
                '.env.example',
                '.gitignore',
            ],
            'Django Configuration': [
                'credit_system/settings.py',
                'credit_system/urls.py',
                'credit_system/wsgi.py',
                'credit_system/celery.py',
            ],
            'Application Files': [
                'core/models.py',
                'core/views.py',
                'core/serializers.py',
                'core/urls.py',
                'core/utils.py',
                'core/tasks.py',
                'core/tests.py',
                'core/admin.py',
            ],
            'Docker & Deployment': [
                'Dockerfile',
                'docker-compose.yml',
            ],
            'Documentation': [
                'README.md',
                'API_DOCUMENTATION.md',
                'QUICKSTART.md',
            ],
        }
        
        for category, files in required_files.items():
            print(f"\n  {category}:")
            for file_name in files:
                file_path = self.project_root / file_name
                if file_path.exists():
                    size_kb = file_path.stat().st_size / 1024
                    self.success.append(f"✓ {file_name} ({size_kb:.1f} KB)")
                else:
                    self.errors.append(f"✗ {file_name} missing")
    
    def verify_data_files(self):
        """Verify sample data files"""
        print("\n📊 Checking Data Files...")
        
        data_files = [
            'data/customer_data.csv',
            'data/loan_data.csv',
        ]
        
        for file_name in data_files:
            file_path = self.project_root / file_name
            if file_path.exists():
                lines = file_path.read_text().split('\n')
                self.success.append(f"✓ {file_name} ({len(lines)} lines)")
            else:
                self.warnings.append(f"⚠ {file_name} missing (optional)")
    
    def verify_dependencies(self):
        """Verify requirements.txt has all necessary packages"""
        print("\n📦 Checking Dependencies...")
        
        required_packages = [
            'Django',
            'djangorestframework',
            'psycopg2-binary',
            'celery',
            'redis',
            'openpyxl',
        ]
        
        req_file = self.project_root / 'requirements.txt'
        if req_file.exists():
            content = req_file.read_text()
            for package in required_packages:
                if package.lower() in content.lower():
                    self.success.append(f"✓ {package} in requirements.txt")
                else:
                    self.errors.append(f"✗ {package} missing from requirements.txt")
        else:
            self.errors.append("✗ requirements.txt not found")
    
    def verify_django_setup(self):
        """Verify Django configuration"""
        print("\n⚙️  Checking Django Configuration...")
        
        settings_file = self.project_root / 'credit_system' / 'settings.py'
        if settings_file.exists():
            content = settings_file.read_text()
            checks = {
                'DATABASES': 'Database configuration',
                'INSTALLED_APPS': 'Installed apps',
                'REST_FRAMEWORK': 'DRF configuration',
                'CELERY': 'Celery configuration',
            }
            
            for key, desc in checks.items():
                if key in content:
                    self.success.append(f"✓ {desc} configured")
                else:
                    self.warnings.append(f"⚠ {desc} might need review")
    
    def verify_models(self):
        """Verify model definitions"""
        print("\n🗄️  Checking Models...")
        
        models_file = self.project_root / 'core' / 'models.py'
        if models_file.exists():
            content = models_file.read_text()
            models = ['Customer', 'Loan']
            
            for model in models:
                if f'class {model}' in content:
                    self.success.append(f"✓ {model} model defined")
                else:
                    self.errors.append(f"✗ {model} model not found")
    
    def verify_api_endpoints(self):
        """Verify API endpoint definitions"""
        print("\n🔌 Checking API Endpoints...")
        
        views_file = self.project_root / 'core' / 'views.py'
        if views_file.exists():
            content = views_file.read_text()
            endpoints = {
                'RegisterView': '/register',
                'CheckEligibilityView': '/check-eligibility',
                'CreateLoanView': '/create-loan',
                'ViewLoanView': '/view-loan',
                'ViewLoansView': '/view-loans',
            }
            
            for view_class, endpoint in endpoints.items():
                if f'class {view_class}' in content:
                    self.success.append(f"✓ {endpoint} endpoint defined")
                else:
                    self.errors.append(f"✗ {endpoint} endpoint missing")
    
    def verify_utils(self):
        """Verify utility functions"""
        print("\n🔧 Checking Utility Functions...")
        
        utils_file = self.project_root / 'core' / 'utils.py'
        if utils_file.exists():
            content = utils_file.read_text()
            functions = [
                'calculate_monthly_emi',
                'calculate_credit_score',
                'get_approval_decision',
            ]
            
            for func in functions:
                if f'def {func}' in content:
                    self.success.append(f"✓ {func} function defined")
                else:
                    self.errors.append(f"✗ {func} function missing")
    
    def verify_docker(self):
        """Verify Docker configuration"""
        print("\n🐳 Checking Docker Configuration...")
        
        docker_files = {
            'Dockerfile': 'Development Dockerfile',
            'docker-compose.yml': 'Docker Compose',
        }
        
        for filename, desc in docker_files.items():
            file_path = self.project_root / filename
            if file_path.exists():
                self.success.append(f"✓ {desc} configured")
            else:
                self.errors.append(f"✗ {desc} missing")
    
    def verify_tests(self):
        """Verify test configuration"""
        print("\n🧪 Checking Tests...")
        
        tests_file = self.project_root / 'core' / 'tests.py'
        if tests_file.exists():
            content = tests_file.read_text()
            test_classes = [
                'EMICalculationTest',
                'CustomerTestCase',
                'LoanTestCase',
                'CreditScoreTestCase',
                'ApprovalDecisionTestCase',
            ]
            
            for test_class in test_classes:
                if f'class {test_class}' in content:
                    self.success.append(f"✓ {test_class} defined")
                else:
                    self.warnings.append(f"⚠ {test_class} missing")
    
    def print_report(self):
        """Print verification report"""
        print("\n" + "="*60)
        print("📋 VERIFICATION REPORT")
        print("="*60 + "\n")
        
        # Success
        if self.success:
            print("✅ PASSED CHECKS:")
            for item in self.success:
                print(f"  {item}")
        
        # Warnings
        if self.warnings:
            print("\n⚠️  WARNINGS:")
            for item in self.warnings:
                print(f"  {item}")
        
        # Errors
        if self.errors:
            print("\n❌ FAILED CHECKS:")
            for item in self.errors:
                print(f"  {item}")
        
        # Summary
        print("\n" + "="*60)
        total_checks = len(self.success) + len(self.errors)
        print(f"Summary: {len(self.success)}/{total_checks} checks passed")
        
        if self.errors:
            print("Status: ❌ FAILED")
            return 1
        elif self.warnings:
            print("Status: ⚠️  WARNING (minor issues found)")
            return 0
        else:
            print("Status: ✅ PASSED")
            return 0
    
    def run_all_checks(self):
        """Run all verification checks"""
        print("\n🚀 Running Credit Approval System Verification...\n")
        
        self.verify_structure()
        self.verify_files()
        self.verify_data_files()
        self.verify_dependencies()
        self.verify_django_setup()
        self.verify_models()
        self.verify_api_endpoints()
        self.verify_utils()
        self.verify_docker()
        self.verify_tests()
        
        return self.print_report()


if __name__ == '__main__':
    verifier = ProjectVerifier()
    exit_code = verifier.run_all_checks()
    sys.exit(exit_code)
