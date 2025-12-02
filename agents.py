import os
import google.generativeai as genai
import json

from dotenv import load_dotenv
load_dotenv()



genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

MODEL = "gemini-2.5-flash-lite"


def patient(conversation:list[dict],sys_prompt = "patient_profile/arthur.md"):

    with open(sys_prompt, "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()


    # Define response schema for your side-agent output
    RESPONSE_SCHEMA = {
        "type": "OBJECT",
        "properties": {
            "answer": {
                "type": "STRING",
                "description": "Patient answer."
            }
        },
        "required": ["answer"]
    }

    model = genai.GenerativeModel(
        MODEL,
        system_instruction=SYSTEM_PROMPT,
    )

    last_conv = conversation[-1]
    if last_conv.get('role') == 'nurse':
        question = last_conv.get('content')

        prompt = f"Nurse question : {question}. Answer this question"

        # ✅ IMPORTANT: Use a **dict** not GenerateContentConfig
        resp = model.generate_content(
            prompt,
            generation_config={
                "response_mime_type": "application/json",
                "response_schema": RESPONSE_SCHEMA
            }
        )

        result = json.loads(resp.text)
        return result

def interview_manager(conversation:list[dict], q_list:list[dict], patient_info:str, sys_prompt = "patient_profile/interview_manager.md"):
    with open(sys_prompt, "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
    RESPONSE_SCHEMA = {
        "type": "OBJECT",
        "properties": {
            "question": {
                "type": "STRING",
                "description": "The single most appropriate follow-up question selected from the provided question list. If end_conversation is true, this can be an empty string."
            },
            "qid": {
                "type": "STRING",
                "description": "Question id for the selected question. If end_conversation is true, this can be an empty string."
            },
            "end_conversation": {
                "type": "BOOLEAN",
                "description": "Set to true if the conversation history provides sufficient information for a diagnosis or if no relevant questions remain. Otherwise false."
            },
            "reasoning": {
                "type": "STRING",
                "description": "A brief explanation of the clinical logic used to select the specific question or the decision to terminate the interview."
            }
        },
        "required": ["question", "end_conversation", "reasoning","qid"]
    }
    model = genai.GenerativeModel(
        "gemini-2.5-flash",
        system_instruction=SYSTEM_PROMPT,
    )

    prompt = f"Patient info :\n{patient_info}\n\nOngoing conversation : \n{json.dumps(conversation)}. \nQuestion List :\n {json.dumps(q_list)}\n\nPick question or decide conversation need to end."

    # ✅ IMPORTANT: Use a **dict** not GenerateContentConfig
    resp = model.generate_content(
        prompt,
        generation_config={
            "response_mime_type": "application/json",
            "response_schema": RESPONSE_SCHEMA
        }
    )

    result = json.loads(resp.text)
    return result

def dynamic_q(conversation:list[dict], sys_prompt = "patient_profile/dynamic_q_gen.md"):
    with open(sys_prompt, "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
    RESPONSE_SCHEMA = {
        "type": "OBJECT",
        "properties": {
            "questions": {
                "type": "ARRAY",
                "description": "Exactly 3 high-priority diagnostic questions.",
                "items": {
                    "type": "STRING"
                }
            }
        },
        "required": ["questions"]
    }
    model = genai.GenerativeModel(
        MODEL,
        system_instruction=SYSTEM_PROMPT,
    )

    prompt = f"Ongoing conversation : {json.dumps(conversation)}. Generate next question."

    # ✅ IMPORTANT: Use a **dict** not GenerateContentConfig
    resp = model.generate_content(
        prompt,
        generation_config={
            "response_mime_type": "application/json",
            "response_schema": RESPONSE_SCHEMA
        }
    )

    result = json.loads(resp.text)
    return result

def nurse(conversation:list[dict], manager_input:str, sys_prompt = "patient_profile/nurse.md"):
    with open(sys_prompt, "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()


    # Define response schema for your side-agent output
    RESPONSE_SCHEMA = {
        "type": "OBJECT",
        "properties": {
            "question": {
                "type": "STRING",
                "description": "Question for patient."
            }
        },
        "required": ["question"]
    }

    model = genai.GenerativeModel(
        MODEL,
        system_instruction=SYSTEM_PROMPT,
    )
    # last_conv = conversation[-1]
    # if last_conv.get('role') == 'patient':
    prompt = f"Ongoing conversation : \n{json.dumps(conversation)}.\n\n Interview manager input : {manager_input}.\n\nAnswer this question"

    # ✅ IMPORTANT: Use a **dict** not GenerateContentConfig
    resp = model.generate_content(
        prompt,
        generation_config={
            "response_mime_type": "application/json",
            "response_schema": RESPONSE_SCHEMA
        }
    )

    result = json.loads(resp.text)
    return result

if __name__ == "__main__":

    # answer = patient(question="What brings you in today?")
    # print(answer)

    conversation = [
        {
            "role" : "nurse",
            "content" : "What brings you in today?"
        },
        {
            "role" : "patient",
            "content" : "Well, honestly... my wife made me come. I\r\nve just been so tired lately. And my stomach... look at it. It\r\ns hard as a rock and swollen. I can barely button my pants."
        }
    ]

    answer = dynamic_q(conversation==conversation)
    print(answer)