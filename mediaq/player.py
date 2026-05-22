import json #tradutor de texto para json
import queue #ferramenta para ordenar lista no smart_shuffle
import random 
from collections import deque 
from datetime import datetime 

from mediaq.models import Track
from mediaq.doubly_linked_list import DoublyLinkedList


class MediaPlayer:
    def __init__(self):
        self.library: dict[int, Track] = {}    #dict é dicionario    
        self.playlist = DoublyLinkedList()          
        self.playlist_name = ""
        self.up_next: deque = deque()           #fila de reprodução   
        self.history: deque = deque(maxlen=20)  #histórico com máximo de 20   





    #ler o arquivo json e formata no dicionario self.library 
    def load_library(self, filepath: str):
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.library.clear()
        for item in data:
            track = Track(
                id=item["id"],
                title=item["title"],
                artist=item["artist"],
                duration=item["duration"],
                rating=item["rating"],
                data_adicao=item["data_adicao"] 
            )
            self.library[track.id] = track

        return len(self.library)

    def list_library(self, by="id"): #ordena e mostra as musicas do dicionario
        tracks = list(self.library.values())
        tracks.sort(key=lambda t: getattr(t, by if by != "title" else "title"))
        return tracks




    def new_playlist(self, name: str): #cria playlist vazia
        self.playlist = DoublyLinkedList()
        self.playlist_name = name

    def add_to_playlist(self, track_id: int): #adiciona musica na playlist pelo id
        if track_id not in self.library:
            raise ValueError(f"Faixa {track_id} não encontrada na biblioteca.")
        track = self.library[track_id]
        self.playlist.add(track)
        if self.playlist.cursor is None:
            self.playlist.reset_cursor()

    def playlist_remove(self, pos: int):
        self.playlist.remove_at(pos - 1) #posicao visivel começa em 1, pro codigo é 0

    def show_playlist(self) -> list[tuple[int, Track, bool]]: #mostra a fila e quem ta tocando
        result = []
        current_node = self.playlist.head
        pos = 1
        while current_node:
            is_cursor = (current_node is self.playlist.cursor) #checa se é o cursor
            result.append((pos, current_node.track, is_cursor))
            current_node = current_node.next
            pos += 1
        return result




    def _play_track(self, track: Track): #toca a musica e anota no historico
        print(f'>>> Tocando: "{track.title}" — {track.artist} ({track.duration_formatada()})')
        self.history.appendleft({
            "id": track.id,
            "title": track.title,
            "artist": track.artist,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })

    def play(self): #da o play na musica atual
        track = self.playlist.current()
        if track is None:
            raise ValueError("Playlist vazia ou cursor não definido.")
        self._play_track(track)
        return track

    def next(self): #pula pra proxima
        if self.up_next: #se tem musica na fila de reprodução, toca ela primeiro
            track = self.up_next.popleft()
            self._play_track(track)
            return track
        else:
            moved = self.playlist.move_next()
            if not moved:
                raise ValueError("Fim da playlist.")
            track = self.playlist.current()
            self._play_track(track)
            return track

    def prev_track(self): #volta a musica
        moved = self.playlist.move_prev()
        if not moved:
            raise ValueError("Já está na primeira faixa.")
        self._play_track(self.playlist.current())




    def enqueue(self, track_id: int): #adiciona na fila de reprodução
        if track_id not in self.library:
            raise ValueError(f"Faixa {track_id} não encontrada.")
        self.up_next.append(self.library[track_id])

    def show_queue(self) -> list:
        return list(self.up_next)




    def show_history(self) -> list:
        return list(self.history)




    def smart_shuffle(self, n: int): #cria playlist inteligente
        #pega so os IDs das que tocaram ha pouco tempo
        recent_ids = [entry["id"] for entry in self.history]

        pq = queue.PriorityQueue() #menor nota passa na frente
        for track in self.library.values():
            if track.id in recent_ids[:5]: #se tocou agora, recebe punicao
                penalidade = 5 - recent_ids.index(track.id)
            else:
                penalidade = 0
            
            chave = -(track.rating * 10) + penalidade #nota 5 vira -50 (maior prioridade)
            pq.put((chave, track.id, track))

        self.playlist = DoublyLinkedList()
        adicionadas = 0
        while not pq.empty() and adicionadas < n:
            _, _, track = pq.get() #joga pontuacao e id no lixo, pega so a musica
            self.playlist.add(track)
            adicionadas += 1
        self.playlist.reset_cursor()




    def save_state(self, filepath: str): #guarda as informações do player pra salvar no arquivo
        playlist_data = []
        cursor_pos = 0
        node = self.playlist.head
        pos = 0
        
        while node: #caminha na fila convertendo musica pra numero de ID
            if node is self.playlist.cursor:
                cursor_pos = pos
            playlist_data.append(node.track.id)
            node = node.next
            pos += 1

        state = { #monta a caixa com as informacoes
            "playlist_name": self.playlist_name,
            "playlist": playlist_data,
            "cursor_pos": cursor_pos,
            "up_next": [t.id for t in self.up_next],
            "history": list(self.history),
        }
        with open(filepath, "w", encoding="utf-8") as f: #salva o arquivo
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load_state(self, filepath: str): #carrega do arquivo e recria o player
        with open(filepath, "r", encoding="utf-8") as f:
            state = json.load(f)

        self.new_playlist(state["playlist_name"])
        for tid in state["playlist"]: #le os IDs e busca a musica no armario
            self.playlist.add(self.library[tid])

        #coloca o cursor de volta no lugar
        node = self.playlist.head
        for _ in range(state["cursor_pos"]):
            node = node.next
        self.playlist.cursor = node

        #recria a fila de reprodução
        self.up_next = deque()
        for tid in state["up_next"]:
            self.up_next.append(self.library[tid])

        #recria o historico
        self.history = deque(state["history"], maxlen=20)