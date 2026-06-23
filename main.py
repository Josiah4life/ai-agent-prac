import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt
from call_function import available_functions, call_function


def generate_content(client: genai.Client, messages: list[types.Content], verbose: bool, user_prompt: str):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0,
            tools=[available_functions]
        )
    )
    
    if response.usage_metadata is None:
        raise RuntimeError("Usage metadata missing from response")
    
    if verbose:
            print(f"User prompt: {user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        
    return response


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    
    parser = argparse.ArgumentParser(description="Chatbox")
    parser.add_argument("user_prompt", type=str, metavar="PROMPT", help="User Prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    
    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]
    
    if api_key == None:
        raise RuntimeError("api key not set")
    client = genai.Client(api_key=api_key)
    
    for _ in range(20):
        try:
            ai_response = generate_content(
                client, 
                messages, 
                verbose=args.verbose, 
                user_prompt=args.user_prompt
            )
        except Exception as api_error:
            print(f"\nCRITICAL API ERROR: {api_error}\n")
            import sys
            sys.exit(1)
        
        if ai_response.candidates:
            for candidate in ai_response.candidates:
                if candidate.content:
                    messages.append(candidate.content)
    
    # response = client.models.generate_content(
    #     model="gemini-2.5-flash",
    #     contents=messages
    # )
    
    # if response.usage_metadata is None:
    #     raise RuntimeError("Usage metadata missing from response")
    
    # prompt_tokens = response.usage_metadata.prompt_token_count
    # response_tokens = response.usage_metadata.candidates_token_count
    
    # print(f"Prompt tokens: {prompt_tokens}")
    # print(f"Response tokens: {response_tokens}")
    
    # print("Response:")
    # print(ai_response)
    # if ai_response.function_calls:
    #     for function_call in ai_response.function_calls:
    #         print(f"Calling function: {function_call.name}({function_call.args})")
    # else:
    #     print(ai_response.text)
    
        function_result = []
    
        if ai_response.function_calls:
            for function_call in ai_response.function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)
                if not function_call_result.parts:
                    raise RuntimeError("Function execution returned a content object with no parts.")
                if function_call_result.parts[0].function_response is None:
                    raise RuntimeError("First part of content object is missing function_response.")
                if function_call_result.parts[0].function_response.response is None:
                    raise RuntimeError("FunctionResponse payload wrapper field is missing.")
                function_result.append(function_call_result.parts[0])
                print(function_call_result.parts[0].function_response.response.get("result"))
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_result))
        else:
            print(ai_response.text)
            break
    else:
        # The "for-else" block triggers only if the loop completed all 20 iterations without hitting a 'break'
        print("Error: The agent reached the maximum number of iterations without generating a final response.")
        import sys
        sys.exit(1)
if __name__ == "__main__":
    main()
