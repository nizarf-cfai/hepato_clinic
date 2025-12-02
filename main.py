import os
from google import genai
import requests
import httpx
import json
import time
import agents
import random
import string
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()




class SimInterview():
    def __init__(self, patient:str):
        self.patient = patient

        with open("patient_profile/arthur.md", "r", encoding="utf-8") as f:
            self.patient_sys = f.read()

        with open("patient_profile/arthur_info.md", "r", encoding="utf-8") as f:
            self.patient_info = f.read()

        with open("questions.json", "r", encoding="utf-8") as f:
            self.q_list = json.load(f)

        self.end_interview = False

        initiate_q = self.q_list.pop(0)
        initiate_q['time'] = self.get_time()
        self.conversation = [
        ]

        self.history = []

    def get_time(self):
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def get_qid(self):
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
    
    def remove_by_qid(self, qid):
        updated_q_list = [item for item in self.q_list if item.get("qid") != qid]
        self.q_list = updated_q_list

    def run(self):
        cycle = 0
        while not self.end_interview:
            print("Cycle :", cycle)
            
            mananger_response = agents.interview_manager(conversation=self.conversation, q_list=self.q_list, patient_info=self.patient_info)
            print("Manager response :", mananger_response)
            manager_input = "[END_CONVERSATION]"
            if mananger_response:
                self.history.append(
                    {
                        "mananger_response" : mananger_response
                    }
                )
                if not mananger_response.get("end_conversation"):
                    followup_q = mananger_response.get('question')
                    self.remove_by_qid(mananger_response.get('qid'))
                    manager_input = followup_q
                else:
                    self.end_interview = True
                    break

            nurse_response = agents.nurse(conversation=self.conversation,manager_input=manager_input)
            print("Nurse response :", nurse_response)
            
            if nurse_response:
                self.history.append(
                    {
                        "nurse_response" : nurse_response
                    }
                )
                self.conversation.append(
                    {
                        "role" : "nurse",
                        "content" : nurse_response.get('question'),
                        "time" : self.get_time()
                    }
                )

            time.sleep(2)

            patient_response = agents.patient(conversation=self.conversation)
            if patient_response:
                self.history.append(
                    {
                        "patient_response" : patient_response
                    }
                )
                self.conversation.append(
                    {
                        "role" : "patient",
                        "content" : patient_response.get('answer'),
                        "time" : self.get_time()
                    }
                )
            print("Patient response :", patient_response)

            time.sleep(2)


            dynamic_q_response = agents.dynamic_q(conversation=self.conversation)
            print("Dynamic Q response :", dynamic_q_response)
            
            if dynamic_q_response:
                self.history.append(
                    {
                        "dynamic_q_response" : dynamic_q_response
                    }
                )
                for q in dynamic_q_response.get('questions'):
                    self.q_list.append(
                        {
                            "role" : "nurse",
                            "content" : q,
                            "qid" : self.get_qid()
                        }
                    )

            

            if cycle == 20:
                break
            cycle += 1


            with open("history.json", "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=4)

            with open("conversation.json", "w", encoding="utf-8") as f:
                json.dump(self.conversation, f, indent=4)


simulation = SimInterview(patient="arthur")
simulation.run()