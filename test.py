#!/usr/bin/env python3
"""
Comprehensive Test Suite for Topic Manager v2
Tests all 9 commands, edge cases, and error handling.
"""

import subprocess
import os
import sys
import json
import tempfile
import shutil
from pathlib import Path
import time

class TopicManagerTests:
    def __init__(self):
        self.test_dir = None
        self.handler = None
        self.passed = 0
        self.failed = 0
        self.start_time = time.time()
    
    def setup(self):
        """Setup test environment with temporary directory."""
        print("🚀 Setting up test environment...")
        self.test_dir = tempfile.mkdtemp(prefix="topic_manager_test_")
        os.chdir(self.test_dir)
        
        # Copy handler to test directory for isolated testing
        current_dir = Path(__file__).parent
        handler_source = current_dir / "handler.py"
        handler_dest = Path(self.test_dir) / "handler.py"
        shutil.copy2(handler_source, handler_dest)
        
        self.handler = f"python3 {handler_dest}"
        print(f"✓ Test directory: {self.test_dir}")
    
    def teardown(self):
        """Cleanup test environment."""
        if self.test_dir:
            os.chdir(Path.home())  # Change out of test dir before deleting
            shutil.rmtree(self.test_dir, ignore_errors=True)
            print(f"🗑️  Cleaned up test directory")
    
    def run_command(self, cmd, expect_success=True):
        """Run a command and return the output."""
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            success = result.returncode == 0
            
            if expect_success and not success:
                print(f"❌ Command failed: {cmd}")
                print(f"   stdout: {result.stdout}")
                print(f"   stderr: {result.stderr}")
                return None, None, False
            
            return result.stdout.strip(), result.stderr.strip(), success
        except Exception as e:
            print(f"❌ Exception running command: {cmd}")
            print(f"   Error: {str(e)}")
            return None, None, False
    
    def assert_equals(self, actual, expected, test_name):
        """Assert that actual equals expected."""
        if actual == expected:
            self.passed += 1
            print(f"✓ {test_name}")
            return True
        else:
            self.failed += 1
            print(f"❌ {test_name}")
            print(f"   Expected: {expected}")
            print(f"   Actual: {actual}")
            return False
    
    def assert_contains(self, text, substring, test_name):
        """Assert that text contains substring."""
        if substring in text:
            self.passed += 1
            print(f"✓ {test_name}")
            return True
        else:
            self.failed += 1
            print(f"❌ {test_name}")
            print(f"   Expected '{substring}' in: {text}")
            return False
    
    def assert_file_exists(self, file_path, test_name):
        """Assert that a file exists."""
        if Path(file_path).exists():
            self.passed += 1
            print(f"✓ {test_name}")
            return True
        else:
            self.failed += 1
            print(f"❌ {test_name}")
            print(f"   File not found: {file_path}")
            return False
    
    def load_topics_json(self):
        """Load and return topics.json data."""
        try:
            with open("topics/topics.json", "r") as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ Failed to load topics.json: {e}")
            return None
    
    def test_init(self):
        """Test workspace initialization."""
        print("\n📂 Testing initialization...")
        
        stdout, stderr, success = self.run_command(f"{self.handler} init")
        self.assert_contains(stdout, "initialized successfully", "Init command output")
        
        # Check directory structure
        self.assert_file_exists("topics/", "Topics directory created")
        self.assert_file_exists("memory/", "Memory directory created")
        self.assert_file_exists("projects/", "Projects directory created")
        self.assert_file_exists("topics/topics.json", "Topics JSON file created")
        
        # Check JSON structure
        data = self.load_topics_json()
        if data:
            self.assert_equals(data.get("active"), None, "No active topic initially")
            self.assert_equals(len(data.get("topics", {})), 0, "No topics initially")
    
    def test_simple_topic_creation(self):
        """Test creating simple topics."""
        print("\n🔸 Testing simple topic creation...")
        
        # Test normal topic creation
        stdout, stderr, success = self.run_command(f"{self.handler} new 'My First Topic'")
        self.assert_contains(stdout, "Created simple topic", "Simple topic creation")
        
        # Check JSON state
        data = self.load_topics_json()
        if data:
            self.assert_equals(data.get("active"), "my-first-topic", "Topic set as active")
            self.assert_equals(len(data.get("topics", {})), 1, "One topic in state")
            
            topic = data["topics"].get("my-first-topic")
            if topic:
                self.assert_equals(topic.get("type"), "simple", "Topic type is simple")
                self.assert_equals(topic.get("status"), "in-progress", "Topic status is in-progress")
        
        # Check memory file creation
        self.assert_file_exists("memory/topic-my-first-topic.md", "Memory file created")
        
        # Test duplicate topic (should show error message)
        stdout, stderr, success = self.run_command(f"{self.handler} new 'My First Topic'")
        if "Error: Topic 'my-first-topic' already exists" in stdout:
            self.passed += 1
            print("✓ Duplicate topic creation properly rejected")
        else:
            self.failed += 1
            print(f"❌ Duplicate topic creation should show error message")
    
    def test_project_creation(self):
        """Test creating projects."""
        print("\n📁 Testing project creation...")
        
        stdout, stderr, success = self.run_command(f"{self.handler} project 'Test Project'")
        self.assert_contains(stdout, "Created project topic", "Project creation")
        
        # Check JSON state
        data = self.load_topics_json()
        if data:
            topic = data["topics"].get("test-project")
            if topic:
                self.assert_equals(topic.get("type"), "project", "Topic type is project")
                self.assert_equals(topic.get("status"), "planning", "Project status is planning")
                self.assert_contains(topic.get("projectDir", ""), "projects/test-project/", "Project directory set")
        
        # Check project directory creation
        self.assert_file_exists("projects/test-project/", "Project directory created")
        self.assert_file_exists("memory/topic-test-project.md", "Project memory file created")
    
    def test_edge_cases(self):
        """Test edge cases and boundary conditions."""
        print("\n⚠️  Testing edge cases...")
        
        # Test special characters in topic names
        stdout, stderr, success = self.run_command(f"{self.handler} new 'Topic with @#$%^&*() chars'")
        data = self.load_topics_json()
        if data and "topic-with-chars" in data["topics"]:
            self.passed += 1
            print("✓ Special characters properly sanitized")
        else:
            self.failed += 1
            print("❌ Special characters not handled properly")
        
        # Test very long topic name
        long_name = "A" * 100 + " very long topic name"
        stdout, stderr, success = self.run_command(f"{self.handler} new '{long_name}'")
        self.assert_contains(stdout, "Created", "Long topic name handled")
        
        # Test empty topic name (should show error)
        stdout, stderr, success = self.run_command(f"{self.handler} new")
        if "Error: Topic name required" in stdout or "Usage:" in stdout:
            self.passed += 1
            print("✓ Empty topic name properly rejected")
        else:
            self.failed += 1
            print("❌ Empty topic name should be rejected")
    
    def test_topic_switching(self):
        """Test switching between topics."""
        print("\n🔄 Testing topic switching...")
        
        # Create multiple topics first
        self.run_command(f"{self.handler} new 'Topic A'")
        self.run_command(f"{self.handler} new 'Topic B'")
        
        # Switch to Topic A
        stdout, stderr, success = self.run_command(f"{self.handler} switch 'Topic A'")
        self.assert_contains(stdout, "Switched to topic", "Topic switch successful")
        
        data = self.load_topics_json()
        if data:
            self.assert_equals(data.get("active"), "topic-a", "Active topic updated")
        
        # Try switching to non-existent topic
        stdout, stderr, success = self.run_command(f"{self.handler} switch 'Non Existent'", expect_success=False)
        if "not found" in stdout:
            self.passed += 1
            print("✓ Non-existent topic switch properly rejected")
        else:
            self.failed += 1
            print("❌ Non-existent topic switch should be rejected")
    
    def test_listing_and_status(self):
        """Test list and status commands."""
        print("\n📋 Testing listing and status...")
        
        # Test empty list
        stdout, stderr, success = self.run_command(f"{self.handler} list")
        if "No topics found" in stdout:
            self.passed += 1
            print("✓ Empty list handled properly")
        else:
            # If topics exist from previous tests
            self.assert_contains(stdout, "Topics:", "List command works with topics")
        
        # Create topics and test listing
        self.run_command(f"{self.handler} new 'List Test Topic'")
        self.run_command(f"{self.handler} project 'List Test Project'")
        
        stdout, stderr, success = self.run_command(f"{self.handler} list")
        self.assert_contains(stdout, "Topics:", "List shows topics header")
        self.assert_contains(stdout, "list-test-topic", "Simple topic in list")
        self.assert_contains(stdout, "list-test-project", "Project in list")
        self.assert_contains(stdout, "active", "Active topic marked")
        
        # Test status command
        stdout, stderr, success = self.run_command(f"{self.handler} status")
        self.assert_contains(stdout, "Topic:", "Status shows topic info")
        self.assert_contains(stdout, "Type:", "Status shows type")
        self.assert_contains(stdout, "Status:", "Status shows status")
        
        # Test status with specific topic
        stdout, stderr, success = self.run_command(f"{self.handler} status 'List Test Topic'")
        self.assert_contains(stdout, "list-test-topic", "Named status works")
    
    def test_notes(self):
        """Test note functionality."""
        print("\n📝 Testing notes...")
        
        # Ensure we have an active topic
        self.run_command(f"{self.handler} new 'Notes Test Topic'")
        
        # Get the actual active topic name to handle sanitization correctly
        data = self.load_topics_json()
        active_topic = data.get("active") if data else None
        
        # Add a note
        stdout, stderr, success = self.run_command(f"{self.handler} note 'This is a test note'")
        self.assert_contains(stdout, "Added note", "Note addition successful")
        
        # Check note in JSON using actual active topic name
        data = self.load_topics_json()
        if data and active_topic:
            topic = data["topics"].get(active_topic)
            if topic and topic.get("notes"):
                self.assert_equals(len(topic["notes"]), 1, "One note added")
                self.assert_contains(topic["notes"][0], "This is a test note", "Note content correct")
        
        # Add multi-word note
        stdout, stderr, success = self.run_command(f"{self.handler} note 'Multi word note with spaces'")
        data = self.load_topics_json()
        if data and active_topic:
            topic = data["topics"].get(active_topic)
            if topic and "notes" in topic:
                notes_count = len(topic["notes"])
                if notes_count == 2:
                    self.passed += 1
                    print("✓ Second note added")
                else:
                    self.failed += 1
                    print(f"❌ Expected 2 notes, got {notes_count} for topic {active_topic}")
            else:
                self.failed += 1
                print("❌ Topic or notes not found after second note")
        
        # Test note without active topic - create clean state
        clean_handler = f"python3 {Path(self.test_dir) / 'handler_clean.py'}"
        handler_source = Path(__file__).parent / "handler.py"
        shutil.copy2(handler_source, Path(self.test_dir) / "handler_clean.py")
        
        # Create temporary clean workspace
        clean_dir = Path(self.test_dir) / "clean_workspace"
        clean_dir.mkdir()
        old_cwd = os.getcwd()
        os.chdir(clean_dir)
        
        # Initialize but don't create topics
        self.run_command(f"{clean_handler} init")
        stdout, stderr, success = self.run_command(f"{clean_handler} note 'Should fail'")
        
        os.chdir(old_cwd)
        
        if "Error: No active topic" in stdout:
            self.passed += 1
            print("✓ Note without active topic properly rejected")
        else:
            self.failed += 1
            print("❌ Note without active topic should be rejected")
    
    def test_promotion(self):
        """Test topic promotion from simple to project."""
        print("\n⬆️  Testing topic promotion...")
        
        # Create simple topic
        self.run_command(f"{self.handler} new 'Promotion Test'")
        
        # Promote it
        stdout, stderr, success = self.run_command(f"{self.handler} promote 'Promotion Test'")
        self.assert_contains(stdout, "Promoted", "Promotion successful")
        
        # Check it became a project
        data = self.load_topics_json()
        if data:
            topic = data["topics"].get("promotion-test")
            if topic:
                self.assert_equals(topic.get("type"), "project", "Topic type changed to project")
                self.assert_equals(topic.get("status"), "planning", "Status changed to planning")
                self.assert_contains(topic.get("projectDir", ""), "projects/promotion-test/", "Project dir added")
        
        # Check project directory was created
        self.assert_file_exists("projects/promotion-test/", "Project directory created on promotion")
        
        # Try promoting project again (should indicate already project)
        stdout, stderr, success = self.run_command(f"{self.handler} promote 'Promotion Test'")
        self.assert_contains(stdout, "already a project", "Re-promotion properly handled")
    
    def test_closing_and_deletion(self):
        """Test closing and deleting topics."""
        print("\n🗑️  Testing closing and deletion...")
        
        # Create topics to test with
        self.run_command(f"{self.handler} new 'Close Test'")
        self.run_command(f"{self.handler} project 'Delete Test'")
        
        # Close simple topic
        stdout, stderr, success = self.run_command(f"{self.handler} close 'Close Test'")
        self.assert_contains(stdout, "Closed topic", "Topic closing successful")
        
        data = self.load_topics_json()
        if data:
            topic = data["topics"].get("close-test")
            if topic:
                self.assert_equals(topic.get("status"), "closed", "Simple topic status changed to closed")
        
        # Close project
        stdout, stderr, success = self.run_command(f"{self.handler} close 'Delete Test'")
        data = self.load_topics_json()
        if data:
            topic = data["topics"].get("delete-test")
            if topic:
                self.assert_equals(topic.get("status"), "complete", "Project status changed to complete")
        
        # Delete topic
        stdout, stderr, success = self.run_command(f"{self.handler} delete 'Close Test'")
        self.assert_contains(stdout, "Deleted topic", "Topic deletion successful")
        
        data = self.load_topics_json()
        if data:
            self.assert_equals("close-test" in data["topics"], False, "Topic removed from JSON")
    
    def test_error_handling(self):
        """Test error handling and invalid commands."""
        print("\n🚨 Testing error handling...")
        
        # Test invalid action
        stdout, stderr, success = self.run_command(f"{self.handler} invalid_action")
        if "invalid choice" in stderr or "Usage:" in stdout:
            self.passed += 1
            print("✓ Invalid action properly rejected")
        else:
            self.failed += 1
            print("❌ Invalid action should be rejected")
        
        # Test operations on non-existent topics
        operations = [
            ("switch 'Non Existent'", "switch non-existent topic"),
            ("close 'Non Existent'", "close non-existent topic"),
            ("delete 'Non Existent'", "delete non-existent topic"),
            ("promote 'Non Existent'", "promote non-existent topic")
        ]
        
        for cmd, desc in operations:
            stdout, stderr, success = self.run_command(f"{self.handler} {cmd}", expect_success=False)
            if "not found" in stdout or "Error:" in stdout:
                self.passed += 1
                print(f"✓ {desc} properly rejected")
            else:
                self.failed += 1
                print(f"❌ {desc} should be rejected")
    
    def test_json_persistence(self):
        """Test JSON state persistence across commands."""
        print("\n💾 Testing JSON persistence...")
        
        # Create state
        self.run_command(f"{self.handler} init")
        self.run_command(f"{self.handler} new 'Persistence Test'")
        self.run_command(f"{self.handler} note 'Persistent note'")
        
        # Load and verify
        data1 = self.load_topics_json()
        
        # Run another command
        self.run_command(f"{self.handler} status")
        
        # Load again and compare
        data2 = self.load_topics_json()
        
        if data1 == data2:
            self.passed += 1
            print("✓ JSON state persists across commands")
        else:
            self.failed += 1
            print("❌ JSON state not properly persisted")
        
        # Test JSON structure integrity
        if data2:
            required_keys = ["active", "topics"]
            for key in required_keys:
                if key in data2:
                    self.passed += 1
                    print(f"✓ JSON has required key: {key}")
                else:
                    self.failed += 1
                    print(f"❌ JSON missing required key: {key}")
    
    def test_memory_file_management(self):
        """Test memory file creation and management."""
        print("\n📁 Testing memory file management...")
        
        # Create topic and check memory file
        self.run_command(f"{self.handler} new 'Memory Test'")
        memory_file = "memory/topic-memory-test.md"
        
        self.assert_file_exists(memory_file, "Memory file created")
        
        # Check memory file content
        try:
            with open(memory_file, 'r') as f:
                content = f.read()
            
            expected_content = ["# Memory Test", "**Type:** simple", "**Status:** in-progress"]
            for expected in expected_content:
                if expected in content:
                    self.passed += 1
                    print(f"✓ Memory file contains: {expected}")
                else:
                    self.failed += 1
                    print(f"❌ Memory file missing: {expected}")
                    
        except Exception as e:
            self.failed += 1
            print(f"❌ Failed to read memory file: {e}")
        
        # Test switch creates archive (mock by switching topics)
        self.run_command(f"{self.handler} new 'Memory Test 2'")
        self.run_command(f"{self.handler} switch 'Memory Test'")
        
        # Archives should be created during switches but we'll just verify
        # the memory file still exists after switch
        self.assert_file_exists(memory_file, "Memory file persists after switch")
    
    def run_all_tests(self):
        """Run all tests."""
        print("🧪 Topic Manager v2 Test Suite")
        print("=" * 50)
        
        try:
            self.setup()
            
            # Run all test methods
            test_methods = [
                self.test_init,
                self.test_simple_topic_creation,
                self.test_project_creation,
                self.test_edge_cases,
                self.test_topic_switching,
                self.test_listing_and_status,
                self.test_notes,
                self.test_promotion,
                self.test_closing_and_deletion,
                self.test_error_handling,
                self.test_json_persistence,
                self.test_memory_file_management
            ]
            
            for test_method in test_methods:
                try:
                    test_method()
                except Exception as e:
                    self.failed += 1
                    print(f"❌ {test_method.__name__} failed with exception: {e}")
            
            # Report results
            self.report_results()
            
        finally:
            self.teardown()
    
    def report_results(self):
        """Report test results."""
        total = self.passed + self.failed
        elapsed = time.time() - self.start_time
        
        print("\n" + "=" * 50)
        print("📊 TEST RESULTS")
        print(f"✅ Passed: {self.passed}")
        print(f"❌ Failed: {self.failed}")
        print(f"📈 Total: {total}")
        print(f"⏱️  Time: {elapsed:.2f}s")
        
        if self.failed == 0:
            print("\n🎉 ALL TESTS PASSED!")
            return True
        else:
            success_rate = (self.passed / total) * 100 if total > 0 else 0
            print(f"\n📉 Success Rate: {success_rate:.1f}%")
            print(f"💡 {self.failed} tests need attention")
            return False

def main():
    """Main test runner."""
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        print("Topic Manager v2 Test Suite")
        print("Usage: python3 test.py")
        print("\nThis will run a comprehensive test suite covering:")
        print("• All 9 commands (init, new, project, switch, list, status, note, promote, close, delete)")
        print("• Edge cases and error handling")
        print("• JSON state persistence")
        print("• Memory file management")
        print("• Boundary conditions")
        return
    
    # Check if we're in the right environment
    current_dir = Path(__file__).parent
    if not (current_dir / "handler.py").exists():
        print("❌ handler.py not found. Please run tests from the skill directory.")
        sys.exit(1)
    
    # Run tests
    test_runner = TopicManagerTests()
    success = test_runner.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()