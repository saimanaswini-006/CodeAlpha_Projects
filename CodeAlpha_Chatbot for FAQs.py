import tkinter as tk
from tkinter import scrolledtext
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

import zipfile
import os
import shutil

# Manually clean up potentially corrupted NLTK punkt data
try:
    appdata = os.environ.get('APPDATA', r'C:\Users\HP\AppData\Roaming')
    punkt_zip = os.path.join(appdata, 'nltk_data', 'tokenizers', 'punkt.zip')
    punkt_dir = os.path.join(appdata, 'nltk_data', 'tokenizers', 'punkt')
    
    if os.path.exists(punkt_zip):
        os.remove(punkt_zip)
    if os.path.exists(punkt_dir):
        shutil.rmtree(punkt_dir)
except Exception as e:
    print(f"Cleanup note: {e}")

# Download required NLTK data (runs once)
print("Checking NLTK data files...")
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('tokenizers/punkt_tab')
    nltk.data.find('corpora/stopwords')
    nltk.data.find('corpora/wordnet')
    print("NLTK data found successfully.")
except (LookupError, zipfile.BadZipFile):
    print("Missing or corrupted NLTK data. Downloading now... (This might take a minute)")
    nltk.download('punkt', force=True)
    nltk.download('punkt_tab', force=True)
    nltk.download('stopwords', force=True)
    nltk.download('wordnet', force=True)
    print("Downloads complete!")

# 1. Collect FAQs related to a topic or product
FAQ_DATA = {
    "What are your working hours?": "Our working hours are Monday to Friday, 9:00 AM to 5:00 PM.",
    "How can I contact support?": "You can contact support via email at support@example.com or call us at 1-800-123-4567.",
    "What is your refund policy?": "We offer a 30-day money-back guarantee for all our products.",
    "Do you offer international shipping?": "Yes, we ship to most countries worldwide. Shipping costs apply.",
    "How do I track my order?": "Once your order ships, we will email you a tracking number and a link to track it.",
    "What payment methods do you accept?": "We accept Visa, MasterCard, PayPal, and Apple Pay.",
    "Can I change my order after placing it?": "You can change your order within 24 hours of placing it by contacting our support team.",
    "How do I reset my password?": "You can reset your password by clicking on 'Forgot Password' at the login screen."
}

questions = list(FAQ_DATA.keys())
answers = list(FAQ_DATA.values())

# 2. Preprocess the text using NLTK (tokenize, clean, etc.)
lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

def preprocess_text(text):
    # Tokenize
    tokens = word_tokenize(text.lower())
    # Remove stopwords and non-alphabetic tokens, then lemmatize
    clean_tokens = [lemmatizer.lemmatize(word) for word in tokens if word.isalnum() and word not in stop_words]
    return " ".join(clean_tokens)

# Preprocess all FAQ questions for the vectorizer
preprocessed_questions = [preprocess_text(q) for q in questions]

# Initialize TF-IDF Vectorizer to convert text to vectors
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(preprocessed_questions)

# 3. Match user questions with the most similar FAQ using cosine similarity
def get_response(user_query):
    # Preprocess the user query in the exact same way
    preprocessed_query = preprocess_text(user_query)
    
    # Transform the query using the fitted vectorizer
    query_vector = vectorizer.transform([preprocessed_query])
    
    # Calculate cosine similarity between query and all FAQs
    similarities = cosine_similarity(query_vector, tfidf_matrix)[0]
    
    # Find the index of the most similar question
    best_match_index = np.argmax(similarities)
    best_similarity = similarities[best_match_index]
    
    # 4. Display the best matching answer (using a threshold)
    if best_similarity > 0.2:
        return answers[best_match_index]
    else:
        return "I'm sorry, I couldn't find a close match for your question. Could you please rephrase it or contact support?"

# 5. Optional: Create a simple chat UI for user interaction
class ChatBotUI:
    def __init__(self, root):
        self.root = root
        self.root.title("FAQ Chatbot (NLP Powered)")
        self.root.geometry("450x550")
        self.root.configure(bg="#e8e8e8")
        
        # Title Label
        title_label = tk.Label(self.root, text="Customer Support FAQ Bot", font=("Helvetica", 14, "bold"), bg="#e8e8e8")
        title_label.pack(pady=10)
        
        # Chat Display Area
        self.chat_display = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, width=50, height=20, font=("Helvetica", 11))
        self.chat_display.pack(padx=15, pady=5, fill=tk.BOTH, expand=True)
        self.chat_display.config(state=tk.DISABLED)
        
        # Input Area Frame
        input_frame = tk.Frame(self.root, bg="#e8e8e8")
        input_frame.pack(fill=tk.X, padx=15, pady=15)
        
        # Entry Box
        self.entry_box = tk.Entry(input_frame, font=("Helvetica", 12))
        self.entry_box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.entry_box.bind("<Return>", self.send_message)
        self.entry_box.focus()
        
        # Send Button
        self.send_button = tk.Button(input_frame, text="Send", command=self.send_message, bg="#007bff", fg="white", font=("Helvetica", 10, "bold"), width=8)
        self.send_button.pack(side=tk.RIGHT)
        
        # Initial Greeting
        self.display_message("Bot", "Hello! I am your AI FAQ assistant. Ask me anything about our services.")
        
    def send_message(self, event=None):
        user_message = self.entry_box.get().strip()
        if not user_message:
            return
            
        # Display user message
        self.display_message("You", user_message)
        self.entry_box.delete(0, tk.END)
        
        # Get and display bot response
        bot_response = get_response(user_message)
        self.display_message("Bot", bot_response)
        
    def display_message(self, sender, message):
        self.chat_display.config(state=tk.NORMAL)
        if sender == "You":
            self.chat_display.insert(tk.END, f"{sender}: ", "user_name")
            self.chat_display.insert(tk.END, f"{message}\n\n", "user_text")
        else:
            self.chat_display.insert(tk.END, f"{sender}: ", "bot_name")
            self.chat_display.insert(tk.END, f"{message}\n\n", "bot_text")
            
        # Simple text formatting
        self.chat_display.tag_config("user_name", foreground="#007bff", font=("Helvetica", 11, "bold"))
        self.chat_display.tag_config("bot_name", foreground="#28a745", font=("Helvetica", 11, "bold"))
        self.chat_display.yview(tk.END)
        self.chat_display.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatBotUI(root)
    root.mainloop()
