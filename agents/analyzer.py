# agents/analyzer.py

import json
from openai import OpenAI

class Analyzer:
    def __init__(self):
        # Initialize OpenAI client with environment variables if provided
        import os
        api_key = os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("OPENAI_BASE_URL")
        
        if api_key and base_url:
            self.client = OpenAI(api_key=api_key, base_url=base_url)
        elif api_key:
            self.client = OpenAI(api_key=api_key)
        else:
            # Fallback to default client (pre-configured in Manus environment)
            self.client = OpenAI()

    def analyze_repo(self, repo_content: dict, tasks: list) -> list:
        """
        Analyze repository content using LLM to determine task status.
        """
        if not repo_content:
            # If no repo content, all tasks remain pending
            return tasks

        # Prepare a summary of the repository structure and key file contents
        repo_summary = "\n".join([f"File: {path}\nContent Snippet: {content[:500]}..." for path, content in list(repo_content.items())[:20]])
        
        task_list_str = "\n".join([f"- {task['title']}" for task in tasks])

        prompt = f"""
        You are an expert software engineer. Analyze the following repository content and determine which of the listed tasks are completed.
        
        Repository Content Summary:
        {repo_summary}
        
        Tasks to Check:
        {task_list_str}
        
        For each task, respond with 'completed' if the functionality is implemented in the code, or 'pending' if it is missing or incomplete.
        Return the result as a JSON object where keys are task titles and values are 'completed' or 'pending'.
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that analyzes code repositories."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            analysis_results = json.loads(response.choices[0].message.content)
            
            for task in tasks:
                status = analysis_results.get(task['title'], 'pending')
                task['status'] = status
                
        except Exception as e:
            print(f"Error during LLM analysis: {e}")
            # Fallback to pending if LLM fails
            for task in tasks:
                task['status'] = 'pending'
                
        return tasks
