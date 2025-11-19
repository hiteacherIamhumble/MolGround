import json
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from transformers.pipelines.text_generation import TextGenerationPipeline

class ChatAgent:

    def __init__(self, pipeline: TextGenerationPipeline, system_prompt: str):
        if pipeline is None:
            raise ValueError("The pipeline cannot be None.") 
        
        if system_prompt is None or system_prompt.strip()=='':
            raise ValueError("The system_prompt must not be empty or contain only whitespace.")
            
        self.pipeline = pipeline
        self.system_prompt = system_prompt
        # set the system prompt as first command in the history
        self.chat_history = [{"role": "system","content": self.system_prompt}]

    # Add max_new_tokens, temperature, top_k, top_p, repetition_penalty
    def chat(self, user_prompt: str, max_tokens: str = 4096) -> str:            
        # concatenate last 
        self.chat_history = self.chat_history + [{"role": "user", "content": user_prompt}]
        
        outputs = self.pipeline(
            self.chat_history,
            max_new_tokens=max_tokens
        )

        llm_response_text = outputs[0]['generated_text'][-1]['content']

        self.chat_history = self.chat_history + [{"role": "assistant", "content": llm_response_text}]

        return llm_response_text
    
    def print_current_history(self):
        print(json.dumps(self.chat_history, indent=2))


class Llama3ChatAgent:
    
    def __init__(self, model_path: str, lora_path=None,
                 system_prompt="You are a chatbot who gives helpful, detailed, and precise answers to the user's questions."):
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_path, padding_side='left')
        self.model = AutoModelForCausalLM.from_pretrained(model_path, device_map = 'auto', 
                                                     low_cpu_mem_usage=True, torch_dtype=torch.float16, trust_remote_code=True)
        if self.tokenizer.pad_token_id is None:
            if self.tokenizer.eos_token_id is not None:
                self.tokenizer.pad_token_id = self.tokenizer.eos_token_id
            else:
                self.tokenizer.pad_token_id = 0
        self.model.eval()
        print(f"Llama3ChatAgent: Model loaded.")

        self.system_prompt = system_prompt
        self.terminators = [self.tokenizer.eos_token_id, self.tokenizer.convert_tokens_to_ids("<|eot_id|>")]
        self.chat_history = [
            {"role": "system", "content": self.system_prompt}
        ]

    def add_user_prompt(self, user_prompt: str):
        self.chat_history.append(
            {"role": "user", "content": user_prompt}
        )
        return self.chat_history
    
    def generate(self, prompt: str, max_new_tokens=1024):
        """
        Generate a response to a user prompt without using any chat history.
        """
        template_prompt = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt}
        ]
        prompt = self.tokenizer.apply_chat_template(template_prompt, tokenize=False, padding=True)
        input_tokens = self.tokenizer(prompt, return_tensors='pt', padding=True)
        input_tokens = input_tokens.to('cuda')
        outputs = self.model.generate(**input_tokens, 
                                    do_sample=True,
                                    temperature=0.7,
                                    pad_token_id=self.tokenizer.eos_token_id,
                                    max_new_tokens=max_new_tokens,
                                    eos_token_id=self.terminators,
                                    top_p=0.9,)
        outputs = outputs[:, input_tokens['input_ids'].shape[1]:]
        llm_output = self.tokenizer.batch_decode(outputs, skip_special_tokens=True)
        for i in range(len(llm_output)):
            if llm_output[i].startswith("assistant\n\n"):
                llm_output[i] = llm_output[i][11:]
        llm_output = llm_output[0]
        return llm_output
    
    def chat(self, user_prompt: str, max_tokens=1024):
        """
        Chat with the model with the self.chat_history being constantly updated.
        """
        # return 'This is a test json output: ```json \{"caption":"Hello Molecular World!"\}``` These are some afterward words for testing as well.'
        template_prompt = self.add_user_prompt(user_prompt)
        prompt = self.tokenizer.apply_chat_template(template_prompt, tokenize=False, padding=True)
        input_tokens = self.tokenizer(prompt, return_tensors='pt', padding=True)
        input_tokens = input_tokens.to('cuda')
        outputs = self.model.generate(**input_tokens, 
                                    do_sample=True,
                                    temperature=0.7,
                                    pad_token_id=self.tokenizer.eos_token_id,
                                    max_new_tokens=max_tokens,
                                    eos_token_id=self.terminators,
                                    top_p=0.9,)
        outputs = outputs[:, input_tokens['input_ids'].shape[1]:]
        llm_output = self.tokenizer.batch_decode(outputs, skip_special_tokens=True)
        for i in range(len(llm_output)):
            if llm_output[i].startswith("assistant\n\n"):
                llm_output[i] = llm_output[i][11:]
        llm_output = llm_output[0]
        self.chat_history.append(
            {"role": "assistant", "content": llm_output}
        )
        return llm_output
    
    def reset_chat_history(self):
        self.chat_history = [
            {"role": "system", "content": self.system_prompt}
        ]