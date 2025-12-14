import requests
import json
import time

def generate_test_cases(context_text, model="phi3:latest", max_retries=3):



    url = "http://localhost:11434/api/generate"
    
    system_prompt = """You are a QA testing expert. Generate test cases in this JSON format:
    {
        "test_cases": [
            {
                "test_id": "given unique identifier",
                "test_name": "Test name",
                "description": "Test description",
                "steps": ["Step 1", "Step 2"],
                "expected_result": "Expected outcome",
                "priority": "High/Medium/Low",
                "test_type": "Functional/Regression/Smoke"
            }
        ]
    } based on the provided context. do not include any explanations, only return the JSON object, the context is in csv format with columns: ID, Requirement, Acceptance Criteria."""
    
    payload = {
        "model": model,
        "prompt": f"Generate test cases for: {context_text}",
        "system": system_prompt,
        "stream": False,
        "options": {"temperature": 0.3}
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.post(url, json=payload, timeout=120)
            response.raise_for_status()
            
            result = response.json()
            generated_text = result["response"].strip()

            print(f"{generated_text}")
            
            return json.loads(generated_text)
            
        except json.JSONDecodeError:
            if attempt < max_retries - 1:
                time.sleep(2)
                continue
            return {"error": "Failed to parse JSON response"}
        except requests.exceptions.RequestException:
            if attempt < max_retries - 1:
                time.sleep(5)
                continue
            return {"error": "API request failed"}
    
    return {"error": "Max retries exceeded"}


if __name__ == "__main__":


    #     User registration functionality:
    # - Email validation
    # - Password requirements: 8+ chars, uppercase, number
    # - Password confirmation
    # - Duplicate email check
    # - Confirmation email
    sample_context = """
    ID, Requirement, Acceptance Criteria
    FR-NAV-101, The website shall feature a sticky top-navigation bar accessible from all sections., Navigation items must link smoothly to their corresponding on-page sections (smooth scrolling).
    FR-NAV-102, The navigation shall highlight the currently visible section as the user scrolls., The active section link must change color or style automatically upon scrolling into the section's viewport.
    FR-NAV-103, The website shall include a "Download CV/Résumé" button in the navigation., Clicking the button must trigger a PDF download of the student's résumé.
    """

    result = generate_test_cases(sample_context)
    
    if "test_cases" in result:
        for test_case in result["test_cases"]:
            print(f"Test ID: {test_case.get('test_id')}")
            print(f"Name: {test_case.get('test_name')}")
            print(f"Priority: {test_case.get('priority')}")
            print(f"Type: {test_case.get('test_type')}")
            print(f"Description: {test_case.get('description')}")
            print("Steps:")
            for i, step in enumerate(test_case.get('steps', []), 1):
                print(f"  {i}. {step}")
            print(f"Expected: {test_case.get('expected_result')}")
            print("-" * 40)
    else:
        print("Error:", result.get('error', 'Unknown error'))
