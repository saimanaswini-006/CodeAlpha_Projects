from tkinter import *
from tkinter import ttk
from googletrans import Translator, LANGUAGES

# Initialize translator
translator = Translator()

# Extend LANGUAGES with Indian and other languages in case they are missing
INDIAN_LANGUAGES = {
    'as': 'assamese', 'bho': 'bhojpuri', 'bn': 'bengali', 'brx': 'bodo', 
    'doi': 'dogri', 'gom': 'konkani', 'gu': 'gujarati', 'hi': 'hindi', 
    'kn': 'kannada', 'ks': 'kashmiri', 'mai': 'maithili', 'ml': 'malayalam', 
    'mni-Mtei': 'manipuri (meiteilon)', 'mr': 'marathi', 'ne': 'nepali', 
    'or': 'odia (oriya)', 'pa': 'punjabi', 'sa': 'sanskrit', 'sat': 'santali', 
    'sd': 'sindhi', 'ta': 'tamil', 'te': 'telugu', 'ur': 'urdu'
}

ALL_LANGUAGES = LANGUAGES.copy()
ALL_LANGUAGES.update(INDIAN_LANGUAGES)

# Mapping from Full Name (Title Case) to code
LANGUAGE_CHOICES = {name.title(): code for code, name in ALL_LANGUAGES.items()}
LANGUAGE_NAMES = sorted(list(LANGUAGE_CHOICES.keys()))

import asyncio

# Function to translate text
def translate_text():
    try:
        src_lang_name = src_lang_combo.get()
        dest_lang_name = dest_lang_combo.get()
        # Lookup language code from full name, default to English/Spanish if not found
        src_lang = LANGUAGE_CHOICES.get(src_lang_name, 'en')
        dest_lang = LANGUAGE_CHOICES.get(dest_lang_name, 'es')
        
        text = input_text.get("1.0", END).strip()
        if text:
            async def run_translation():
                t = Translator()
                res = t.translate(text, src=src_lang, dest=dest_lang)
                import inspect
                if inspect.isawaitable(res):
                    res = await res
                return res
            
            translated = asyncio.run(run_translation())
                
            output_text.delete("1.0", END)
            output_text.insert("1.0", translated.text)
        else:
            output_text.delete("1.0", END)
            output_text.insert("1.0", "Please enter text to translate.")
    except Exception as e:
        output_text.delete("1.0", END)
        output_text.insert("1.0", f"Error: {str(e)}")

# Create main window
root = Tk()
root.geometry("1100x600")
root.resizable(0, 0)
root.title("Google Translator")
root['bg'] = 'skyblue'

# Title label
Label(root, text="Language Translator", font=('Arial', 20, 'bold'), bg='skyblue').pack(pady=10)

# Frame for input
input_frame = Frame(root, bg='skyblue')
input_frame.pack(pady=10)

Label(input_frame, text="Input Text:", font=('Arial', 12), bg='skyblue').grid(row=0, column=0, sticky=W)
input_text = Text(input_frame, height=5, width=50, font=('Arial', 10))
input_text.grid(row=1, column=0, padx=10)

# Language selection
lang_frame = Frame(root, bg='skyblue')
lang_frame.pack(pady=10)

Label(lang_frame, text="Source Language:", font=('Arial', 12), bg='skyblue').grid(row=0, column=0, padx=10)
src_lang_combo = ttk.Combobox(lang_frame, values=LANGUAGE_NAMES, state="readonly", width=20)
src_lang_combo.set('English')  # Default to English
src_lang_combo.grid(row=0, column=1)

Label(lang_frame, text="Target Language:", font=('Arial', 12), bg='skyblue').grid(row=0, column=2, padx=10)
dest_lang_combo = ttk.Combobox(lang_frame, values=LANGUAGE_NAMES, state="readonly", width=20)
dest_lang_combo.set('Hindi')  # Default to Hindi
dest_lang_combo.grid(row=0, column=3)

# Translate button
translate_btn = Button(root, text="Translate", command=translate_text, font=('Arial', 12, 'bold'), bg='lightgreen')
translate_btn.pack(pady=10)

# Frame for output
output_frame = Frame(root, bg='skyblue')
output_frame.pack(pady=10)

Label(output_frame, text="Translated Text:", font=('Arial', 12), bg='skyblue').grid(row=0, column=0, sticky=W)
output_text = Text(output_frame, height=5, width=50, font=('Arial', 10))
output_text.grid(row=1, column=0, padx=10)

# Run the app
root.mainloop()