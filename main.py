import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from tkinter import *

df= pd.read_csv("all_games.csv")
df.dropna(subset= ["summary", "name"], inplace=True)
df= df.reset_index(drop=True)

df["summary"]= df["summary"].str.lower()
df["summary"]= df["summary"].str.replace(r'[^\w\s]', "", regex=True)
indices= pd.Series(df.index, index=df["name"].str.lower()).drop_duplicates()

tfidf= TfidfVectorizer(stop_words="english")
tfidf_matrix= tfidf.fit_transform(df["summary"])
cosine_sim= cosine_similarity(tfidf_matrix, tfidf_matrix)

def get_recommendations(title, cosine_sim=cosine_sim):
    title= title.lower()
    try:
        idx= indices[title]
        if isinstance(idx, pd.Series):
            idx= idx.iloc[0]
    except KeyError:
        return "The game was not found, please check the name or delete the score next to it."

    sim_scores= list(enumerate(cosine_sim[idx]))
    sim_scores= sorted(sim_scores, key=lambda x: x[1], reverse=True)
    
    seen_games= set()
    unique_recommendations= []
    seen_games.add(df["name"].iloc[idx])

    for i, score in sim_scores:
        game_name= df["name"].iloc[i]
        game_score= df["meta_score"].iloc[i]
        game_platform= df["platform"].iloc[i]
        if game_name not in seen_games:
            unique_recommendations.append((game_name, game_score, game_platform))
            seen_games.add(game_name)
        
        if len(unique_recommendations) == 15:
            break
    return unique_recommendations

def list_recommendations():
    user_input= game_entry.get()
    recommendations= get_recommendations(user_input)
    result_listbox.delete(0, END)

    if isinstance(recommendations, str):
        result_listbox.insert(END, recommendations)
    else:
        for game_name, score, platform in recommendations:
            result_listbox.insert(END, f"{game_name} - {score} - {platform.strip()}")

def update_suggestions(event):
    search_term= game_entry.get().lower()
    if event.keysym == "Return":
        return
    
    result_listbox.delete(0, END)
    if len(search_term) > 1:
        matches= [name for name in df["name"] if search_term in name.lower()]
        for match in matches[:15]:
            result_listbox.insert(END, match)

def on_select(event):
    if not result_listbox.curselection():
        return
    
    selected_text= str(result_listbox.get(result_listbox.curselection()))
    selected_text= selected_text.replace("{", "").replace("}", "")

    if " - " in selected_text:
        game_name = selected_text.split(" - ")[0]
    else:
        game_name= selected_text

    game_entry.delete(0, END)
    game_entry.insert(0, game_name.strip())

window= Tk()
window.title("Game Recommendation System")
window.minsize(650,450)
window.columnconfigure(0, weight=1)
window.columnconfigure(1, weight=1)

title_label= Label(window, text="Game Recommendation System", font=("Arial", 20, "bold"))
title_label.grid(row=0, column=0, columnspan=2, padx=10, pady=(20,5))

game_label= Label(window, text="Enter the Game: ", font=("Arial", 10, "bold"))
game_label.grid(row=1, column=0, padx=5, pady=10, sticky="e")

game_entry= Entry(window, width=30)
game_entry.grid(row=1, column=1, padx=5, pady=10, sticky="w")
game_entry.bind("<KeyRelease>", update_suggestions)

game_button= Button(window, text="Recommend", command=list_recommendations, font=("Arial", 10, "bold"))
game_button.grid(row=2, column=0, columnspan=2, padx=5, pady=10)

result_listbox= Listbox(window, width=70, height=15)
result_listbox.grid(row=3, column=0, columnspan=2, padx=10, pady=10)
result_listbox.bind("<<ListboxSelect>>", on_select)

window.bind("<Return>", lambda event: list_recommendations())
window.mainloop()