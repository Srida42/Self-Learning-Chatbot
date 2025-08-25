""""

import json
from difflib import get_close_matches

def load_knowledge_base(file_path: str) -> dict:
    with open(file_path, "r") as file:
        data: dict = json.load(file)
    return data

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

def chat_bot():
    knowledge_base: dict = load_knowledge_base("knowledge_base.json")
    print('🤖 <- this bot can answer your questions! type "help" if you need anything else.\n')

    while True:
        user_input: str = input("you: ").lower().strip()

        if user_input == "quit":
            print("🤖: byeee")
            break

        elif user_input == "help":
            print("🤖: here are the commands i know:")
            print("    help   -> show this menu")
            print("    list   -> show all questions i know")
            print("    delete -> delete a question/answer")
            print("    edit   -> edit an answer")
            print("    quit   -> exit the chat")

        elif user_input == "list":
            if knowledge_base["questions"]:
                print("🤖: here's what i know so far:")
                for i, q in enumerate(knowledge_base["questions"], start=1):
                    print(f"    {i}. {q['question']} -> {q['answer']}")
            else:
                print("🤖: i don't know anything yet. teach me something!")

        elif user_input == "delete":
            if not knowledge_base["questions"]:
                print("🤖: i don't know anything to delete yet.")
                continue
            print("🤖: type the number of the question you want me to forget (or type 'help' to view the list again)")
            while True:
                choice = input("number/help: ").strip().lower()
                if choice == "help":
                    print("🤖: type 'list' to see all questions i know.")
                    break  # exit back to main loop
                elif choice.isdigit():
                    idx = int(choice) - 1
                    if 0 <= idx < len(knowledge_base["questions"]):
                        removed = knowledge_base["questions"].pop(idx)
                        save_knowledge_base("knowledge_base.json", knowledge_base)
                        print(f"🤖: got it, i forgot '{removed['question']}'.")
                    else:
                        print("🤖: invalid number!")
                    break
                else:
                    print("🤖: please type a valid number or 'help'.")

        elif user_input == "edit":
            if not knowledge_base["questions"]:
                print("🤖: i don't know anything to edit yet!")
                continue
            print("🤖: type the number of the question you want to edit (or type 'help' to view the list again)")
            while True:
                choice = input("number/help: ").strip().lower()
                if choice == "help":
                    print("🤖: type 'list' to see all questions i know.")
                    break
                elif choice.isdigit():
                    idx = int(choice) - 1
                    if 0 <= idx < len(knowledge_base["questions"]):
                        new_answer = input("🤖: type the new answer: ")
                        knowledge_base["questions"][idx]["answer"] = new_answer
                        save_knowledge_base("knowledge_base.json", knowledge_base)
                        print("🤖: updated successfully!")
                    else:
                        print("🤖: invalid number!")
                    break
                else:
                    print("🤖: please type a valid number or 'help'.")

        else:
            best_match: str | None = find_best_match(user_input, [q["question"] for q in knowledge_base["questions"]])

            if best_match:
                answer: str = get_answer_for_question(best_match, knowledge_base)
                print("🤖:", answer)
            else:
                print("🤖: i don't know how to answer that (ᴗ_ ᴗ。) can you teach me?")
                new_answer: str = input("type the answer or 'skip' to skip: ")
                
                if new_answer.lower() != "skip":
                    knowledge_base["questions"].append({"question": user_input, "answer": new_answer})
                    save_knowledge_base("knowledge_base.json", knowledge_base)
                    print("🤖: thank you! now i've learnt a new response (‾◡◝)")

if __name__ == "__main__":
    chat_bot()


"""