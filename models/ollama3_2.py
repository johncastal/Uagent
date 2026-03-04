from ollama import chat


def ollama3_2(prompt):
    response = chat(
        model='llama3.2',
        messages=[{'role': 'user', 'content': prompt}],
    )
    return response.message.content

#test
if __name__ == "__main__": 

    response = ollama3_2("hello")
    print(response)