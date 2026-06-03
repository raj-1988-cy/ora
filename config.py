import os
from dotenv import load_dotenv

load_dotenv()

AZURE_API_KEY = os.getenv("AZURE_API_KEY")

AZURE_ENDPOINT = "https://misinfraaiservicedev.cognitiveservices.azure.com/"   
AZURE_DEPLOYMENT = "misinfrasys-gpt-5-mini"    
AZURE_API_VERSION = "2024-04-01-preview"