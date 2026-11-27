"""
env_setup.py

This submission requires env_setup.py to be present in the same directory.
It is the equivalent of gpt_manager.py but for azure. """

from openai import OpenAI
import os
#from dotenv import load_dotenv

#load_dotenv()  # Load environment variables from .env file


#openAI_api_key = "ENTER YOUR API KEY HERE"
#openAI_api_key = os.environ.get("AZURE_OPENAI_API_KEY")

# https://czechgames.com/files/rules/codenames-rules-en.pdf
# Codemaster = Spymaster, Guesser = Field Operative
game_rules = """
Codenames is a word-based game of language understanding and communication.
Players are split into two teams (red and blue), with each team consisting of a Codemaster and Guesser.
Setup:
At the start of the game, the board consists of 25 English words.
The Codemasters on each team has access to a hidden map that tells them the identity of all of the words (Red, Blue, Civilian or Assassin).
The Guessers on each team do not have access to this map, and so do not know the identity of any words.
Players need to work as a team to select their words as quickly as possible, while minimizing the number of incorrect guesses.
Turns:
At the start of each team's turn, the Codemaster supplies a clue and a number (the number of words related to that clue).
The clue must:
- Be semantically related to the words the Codemaster wants their Guesser to guess.
- Be a single English word.
- NOT be derived from or derive one of the words on the board.
The Guesser then selects from the remaining words on he board, based on the which words are most associated with the Codemaster's clue.
The identity of the selected word is then revealed to all players.
If the Guesser selected a word that is their team's colour, then they may get to pick another word.
The Guesser must always make at least one guess each turn, and can guess up to one word more than the number provided in the Codemaster's clue.
If a Guesser selects a word that is not their team's colour, their turn ends.
The Guesser can choose to stop selecting words (ending their turn) any time after the first guess.
Ending:
Play proceeds, passing back and forth, until one of three outcomes is achieved:
All of the words of your team's colour have been selected -- you win
All of the words of the other team's colour have been selected -- you lose
You select the assassin tile -- you lose

"""


class GPT:

    def __init__(self, system_prompt, version):
        super().__init__()
        self.model_version = version
        openAI_api_key = os.environ.get("AZURE_OPENAI_API_KEY")
        if not openAI_api_key:
            raise ValueError(
                "No OpenAI API key found. Make sure env_setup.setup_environment() has been called (it populates OPENAI_API_KEY), or pass api_key= explicitly."
            ) 
        self.deployment_name = os.environ.get("DEPLOYMENT_NAME")
        if not self.deployment_name:
            raise ValueError("DEPLOYMENT_NAME is not set (env var locally, Kaggle secret on Kaggle).")
       
        self.client = OpenAI(base_url=os.environ.get("AZURE_OPENAI_ENDPOINT"), api_key=openAI_api_key)
        #self.client = AzureOpenAI(
        #    api_key=openAI_api_key,
        #    azure_endpoint=os.environ.get("AZURE_OPENAI_ENDPOINT") )
        self.conversation_history = [{"role": "system", "content": system_prompt}]

    def talk_to_ai(self, prompt):
        self.conversation_history.append({"role": "user", "content": prompt})
        response = self.client.chat.completions.create(
            messages=self.conversation_history,
            model=self.deployment_name,
            max_completion_tokens=1024,
            #reasoning_effort="low", #temporary for testing
        ).choices[0].message.content
        self.conversation_history.append({"role": "assistant", "content": response})
        return response
        #   model=self.model_version, max_tokens=512

        #togliendo la ricerca web tramite azure AI l'AI codemaster inizia a dare parecchi invalid clues!
        # sembra il modo per averlo performante tramite gpt-5-mini senza embedding è quello di
        #attivare la ricerca web tramite azure AI, ma ha un prezzo non basso 
        # (circa 6 EUR per simple_example.py tramite azure cognitive search) 
        #fa un ottimo lavoro però non so se sarà in grado di sostenere completamente costi 
        #durante le competizione 
        #togliere la ricerca web tramite azure AI abbassa il costo a circa 0,075 EUR per simple_example.py
        
        #  togliendo il massimo numero di token
        # adesso genera meno invalid clues, l'obiettivo è azzerarli

class Ollama_local:
    def __init__(self, system_prompt, version):
        super().__init__()
        self.model_version = version
        self.client = OpenAI(base_url="http://localhost:11434/v1", api_key="")  # Ollama does not require an API key
        self.conversation_history = [{"role": "system", "content": system_prompt}]

    def talk_to_ai(self, prompt):
        self.conversation_history.append({"role": "user", "content": prompt})
        import requests
        response = requests.post(
            f"http://localhost:11434/v1/chat/completions",
            json={
                "model": self.model_version,
                "messages": self.conversation_history,
                "max_tokens": 512
            }
        ).json()
        ai_response = response['choices'][0]['message']['content']
        self.conversation_history.append({"role": "assistant", "content": ai_response})
        return ai_response