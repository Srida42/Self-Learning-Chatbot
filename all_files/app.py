from flask import Flask, request, jsonify, render_template, session
import json
from difflib import get_close_matches

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this to a random secret key

def load_knowledge_base(file_path: str) -> dict:
    try:
        with open(file_path, "r") as file:
            data: dict = json.load(file)
        return data
    except FileNotFoundError:
        return {"questions": []}

def save_knowledge_base(file_path: str, data: dict) -> None:
    with open(file_path, "w") as file:
        json.dump(data, file, indent=2)

def find_best_match(user_question: str, questions: list[str]) -> str | None:
    matches: list = get_close_matches(user_question, questions, n=1, cutoff=0.6)
    return matches[0] if matches else None

def get_answer_for_question(question: str, knowledge_base: dict) -> str | None:
    for q in knowledge_base["questions"]:
        if q["question"] == question:
            return q["answer"]

@app.route('/')
def home():
    session.clear()  
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message', '').strip()
    knowledge_base = load_knowledge_base("knowledge_base.json")
    
    current_action = session.get('action', '')
    current_question = session.get('question', '')
    edit_index = session.get('edit_index', None)
    
    if not user_input:
        return jsonify({'response': '🤖 <- this bot can answer your questions! type "help" if you need anything else.'})
    
    if current_action == 'teach':
        if user_input.lower() != "skip":
            question_exists = False
            for q in knowledge_base["questions"]:
                if q["question"].lower() == current_question.lower():
                    question_exists = True
                    break
            
            if not question_exists:
                knowledge_base["questions"].append({"question": current_question, "answer": user_input})
                save_knowledge_base("knowledge_base.json", knowledge_base)
                response = '🤖: thank you! now i\'ve learnt a new response (‾◡◝)'
            else:
                response = '🤖: i already know that question! but thank you anyway (‾◡◝)'
        else:
            response = '🤖: okay, skipped learning that one.'
        
        session.pop('action', None)
        session.pop('question', None)
        return jsonify({'response': response})
    
    elif current_action == 'edit_answer':
        if edit_index is not None and 0 <= edit_index < len(knowledge_base["questions"]):
            knowledge_base["questions"][edit_index]["answer"] = user_input
            save_knowledge_base("knowledge_base.json", knowledge_base)
            response = '🤖: updated successfully!'
        else:
            response = '🤖: something went wrong with the edit.'
        
        session.pop('action', None)
        session.pop('edit_index', None)
        return jsonify({'response': response})
    
    user_input_lower = user_input.lower()
    
    if user_input_lower == "quit":
        return jsonify({'response': '🤖: byeee'})
    
    elif user_input_lower == "help":
        response = '🤖: here are the commands i know:\n'
        response += '    help   -> show this menu\n'
        response += '    list   -> show all questions i know\n'
        response += '    delete -> delete a question/answer\n'
        response += '    edit   -> edit an answer\n'
        response += '    quit   -> exit the chat'
        return jsonify({'response': response})
    
    elif user_input_lower == "list":
        if knowledge_base["questions"]:
            response = '🤖: here\'s what i know so far:\n'
            for i, q in enumerate(knowledge_base["questions"], start=1):
                response += f"    {i}. {q['question']} -> {q['answer']}\n"
        else:
            response = '🤖: i don\'t know anything yet. teach me something!'
        return jsonify({'response': response})
    
    elif user_input_lower == "delete":
        if not knowledge_base["questions"]:
            return jsonify({'response': '🤖: i don\'t know anything to delete yet.'})
        
        session['action'] = 'delete_prompt'
        
        response = '🤖: here are all the questions I know. Please type the number of the one you want to delete:\n'
        for i, q in enumerate(knowledge_base["questions"], start=1):
            response += f"    {i}. {q['question']}\n"
        response += 'Or type "cancel" to go back.'
        return jsonify({'response': response})
    
    elif user_input_lower == "edit":
        if not knowledge_base["questions"]:
            return jsonify({'response': '🤖: i don\'t know anything to edit yet!'})
        
        session['action'] = 'edit_prompt'
        
        response = '🤖: here are all the questions I know. Please type the number of the one you want to edit:\n'
        for i, q in enumerate(knowledge_base["questions"], start=1):
            response += f"    {i}. {q['question']}\n"
        response += 'Or type "cancel" to go back.'
        return jsonify({'response': response})
    
    elif session.get('action') == 'delete_prompt':
        if user_input_lower == 'cancel':
            session.pop('action', None)
            return jsonify({'response': '🤖: delete cancelled.'})
        
        if user_input.isdigit():
            idx = int(user_input) - 1
            if 0 <= idx < len(knowledge_base["questions"]):
                removed = knowledge_base["questions"].pop(idx)
                save_knowledge_base("knowledge_base.json", knowledge_base)
                session.pop('action', None)
                return jsonify({'response': f'🤖: got it, i forgot \'{removed["question"]}\'.'})
            else:
                return jsonify({'response': '🤖: invalid number!'})
        else:
            return jsonify({'response': '🤖: please type a valid number or "cancel".'})
    
    elif session.get('action') == 'edit_prompt':
        if user_input_lower == 'cancel':
            session.pop('action', None)
            return jsonify({'response': '🤖: edit cancelled.'})
        
        if user_input.isdigit():
            idx = int(user_input) - 1
            if 0 <= idx < len(knowledge_base["questions"]):
                session['action'] = 'edit_answer'
                session['edit_index'] = idx
                return jsonify({'response': f'🤖: editing question: {knowledge_base["questions"][idx]["question"]}. Please type the new answer:'})
            else:
                return jsonify({'response': '🤖: invalid number!'})
        else:
            return jsonify({'response': '🤖: please type a valid number or "cancel".'})
    
    else:
        best_match = find_best_match(user_input_lower, [q["question"].lower() for q in knowledge_base["questions"]])
        
        if best_match:
            original_question = None
            for q in knowledge_base["questions"]:
                if q["question"].lower() == best_match:
                    original_question = q["question"]
                    break
            
            if original_question:
                answer = get_answer_for_question(original_question, knowledge_base)
                return jsonify({'response': f'🤖: {answer}'})
        
        session['action'] = 'teach'
        session['question'] = user_input  
        return jsonify({'response': '🤖: i don\'t know how to answer that (ᴗ_ ᴗ。) can you teach me? please type the answer or "skip" to skip:'})

if __name__ == "__main__":
    app.run(debug=True)