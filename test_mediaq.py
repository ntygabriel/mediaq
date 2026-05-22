"""
SMD0033 - Estrutura de Dados
Prof. Ernesto Trajano

Bateria de testes para o Mini-Projeto 2 — Sequenciador de Mídia.

================================================================
INTERFACE ESPERADA PELOS TESTES
================================================================

Os testes deste arquivo assumem a seguinte organização do projeto:

    mediaq/
        __init__.py
        models.py
        doubly_linked_list.py
        player.py

E a seguinte interface mínima:

----------------------------------------------------------------
mediaq.models.Track
----------------------------------------------------------------
    Track(id: int, title: str, artist: str, duration: int,
          rating: int, data_adicao: str)

Atributos acessíveis (propriedades ou atributos públicos):
    .id, .title, .artist, .duration, .rating, .data_adicao

----------------------------------------------------------------
mediaq.doubly_linked_list.DoublyLinkedList
----------------------------------------------------------------
    add(item)            -> anexa item ao final
    remove_at(pos)       -> remove item na posição (0-based)
    current()            -> retorna item sob o cursor; None se vazia
    move_next()          -> avança o cursor; True se moveu, False senão
    move_prev()          -> retrocede o cursor; True/False idem
    reset_cursor()       -> cursor volta ao primeiro item
    cursor_position()    -> índice atual do cursor (int) ou -1 se vazia
    __len__()            -> tamanho
    __iter__()           -> itera do início ao fim

----------------------------------------------------------------
mediaq.player.MediaPlayer
----------------------------------------------------------------
    load_library(path: str)             -> carrega CSV ou JSON na biblioteca
    list_library(by='id')               -> lista (cópia) ordenada
    new_playlist(name: str)             -> cria playlist vazia atual
    add_to_playlist(track_id: int)      -> adiciona à playlist atual (final)
    remove_from_playlist(pos: int)
    enqueue(track_id: int)              -> adiciona à Up Next
    play()                              -> "toca" a faixa atual (registra
                                           em history); retorna a Track
    next()                              -> respeita precedência Up Next;
                                           registra em history; retorna Track
    prev()                              -> apenas retrocede o cursor;
                                           retorna a nova faixa atual
    smart_shuffle(n: int)               -> gera nova playlist com n faixas
                                           via queue.PriorityQueue;
                                           a playlist atual passa a ser ela
    save_state(path: str)
    load_state(path: str)

Atributos públicos lidos pelos testes:
    .library            -> dict {id -> Track}  (ou estrutura iterável de Tracks)
    .playlist           -> DoublyLinkedList
    .up_next            -> coleção FIFO (deque ou Queue)
    .history            -> collections.deque(maxlen=20)

================================================================

Uso:
    python -m unittest test_mediaq.py -v
"""
import json
import os
import tempfile
import unittest
from collections import deque


# ----------------------------------------------------------------
# Imports do projeto do aluno. Falham com mensagem clara se ausentes.
# ----------------------------------------------------------------
try:
    from mediaq.models import Track
    from mediaq.doubly_linked_list import DoublyLinkedList
    from mediaq.player import MediaPlayer
except ImportError as e:
    raise ImportError(
        "Não foi possível importar mediaq.{models,doubly_linked_list,player}. "
        "Verifique a estrutura do projeto descrita no enunciado. "
        f"Erro original: {e}"
    )


# ================================================================
# Utilitários
# ================================================================

def _mk_track(i, rating=3):
    return Track(
        id=i,
        title=f"Faixa {i}",
        artist=f"Artista {i}",
        duration=120 + i,
        rating=rating,
        data_adicao="2025-01-01",
    )


def _write_library(tracks):
    """Escreve uma library JSON temporária e retorna o caminho."""
    fd, path = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(
            [
                {
                    "id": t.id,
                    "title": t.title,
                    "artist": t.artist,
                    "duration": t.duration,
                    "rating": t.rating,
                    "data_adicao": t.data_adicao,
                }
                for t in tracks
            ],
            f,
        )
    return path


# ================================================================
# 1. Lista Duplamente Encadeada
# ================================================================
class TestDoublyLinkedList(unittest.TestCase):

    def test_empty_list_has_length_zero_and_no_current(self):
        dll = DoublyLinkedList()
        self.assertEqual(len(dll), 0)
        self.assertIsNone(dll.current())

    def test_add_appends_to_end_and_iteration_preserves_order(self):
        dll = DoublyLinkedList()
        for i in range(5):
            dll.add(i)
        self.assertEqual(len(dll), 5)
        self.assertEqual(list(dll), [0, 1, 2, 3, 4])

    def test_cursor_starts_at_first_item_after_first_add(self):
        dll = DoublyLinkedList()
        dll.add("a")
        self.assertEqual(dll.current(), "a")

    def test_move_next_walks_through_list_and_stops_at_end(self):
        dll = DoublyLinkedList()
        for x in ["a", "b", "c"]:
            dll.add(x)
        dll.reset_cursor()
        self.assertEqual(dll.current(), "a")

        self.assertTrue(dll.move_next())
        self.assertEqual(dll.current(), "b")

        self.assertTrue(dll.move_next())
        self.assertEqual(dll.current(), "c")

        # já está no fim — move_next deve retornar False e cursor não muda
        self.assertFalse(dll.move_next())
        self.assertEqual(dll.current(), "c")

    def test_move_prev_walks_back_and_stops_at_start(self):
        dll = DoublyLinkedList()
        for x in ["a", "b", "c"]:
            dll.add(x)
        # move até o final
        dll.move_next()
        dll.move_next()
        self.assertEqual(dll.current(), "c")

        self.assertTrue(dll.move_prev())
        self.assertEqual(dll.current(), "b")
        self.assertTrue(dll.move_prev())
        self.assertEqual(dll.current(), "a")

        # já está no início — move_prev deve retornar False
        self.assertFalse(dll.move_prev())
        self.assertEqual(dll.current(), "a")

    def test_remove_at_removes_item_in_position(self):
        dll = DoublyLinkedList()
        for x in ["a", "b", "c", "d"]:
            dll.add(x)
        dll.remove_at(1)  # remove "b"
        self.assertEqual(list(dll), ["a", "c", "d"])
        dll.remove_at(0)  # remove "a"
        self.assertEqual(list(dll), ["c", "d"])
        dll.remove_at(1)  # remove "d" (último)
        self.assertEqual(list(dll), ["c"])

    def test_remove_at_invalid_position_raises(self):
        dll = DoublyLinkedList()
        dll.add("a")
        with self.assertRaises((IndexError, ValueError)):
            dll.remove_at(5)

    def test_reset_cursor_returns_to_start(self):
        dll = DoublyLinkedList()
        for x in [10, 20, 30]:
            dll.add(x)
        dll.move_next()
        dll.move_next()
        self.assertEqual(dll.current(), 30)
        dll.reset_cursor()
        self.assertEqual(dll.current(), 10)

    def test_large_sequence_of_adds_and_removes(self):
        dll = DoublyLinkedList()
        for i in range(100):
            dll.add(i)
        self.assertEqual(len(dll), 100)
        # remove os 50 da frente
        for _ in range(50):
            dll.remove_at(0)
        self.assertEqual(len(dll), 50)
        self.assertEqual(list(dll), list(range(50, 100)))


# ================================================================
# 2. Carga de biblioteca
# ================================================================
class TestLibraryLoad(unittest.TestCase):

    def setUp(self):
        self.tracks = [_mk_track(i, rating=(i % 5) + 1) for i in range(1, 11)]
        self.path = _write_library(self.tracks)

    def tearDown(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    def test_load_library_populates_library(self):
        mp = MediaPlayer()
        mp.load_library(self.path)
        # library pode ser dict ou outra coleção iterável; testamos por id
        ids = sorted(t.id for t in self._tracks_from(mp.library))
        self.assertEqual(ids, list(range(1, 11)))

    def _tracks_from(self, lib):
        if isinstance(lib, dict):
            return list(lib.values())
        return list(lib)


# ================================================================
# 3. Up Next: precedência sobre a playlist
# ================================================================
class TestUpNextPrecedence(unittest.TestCase):
    """A regra fundamental do projeto: ao executar `next`, se a Up Next
    não estiver vazia, ela tem precedência sobre a próxima faixa da playlist."""

    def setUp(self):
        self.tracks = [_mk_track(i) for i in range(1, 6)]  # ids 1..5
        self.path = _write_library(self.tracks)
        self.mp = MediaPlayer()
        self.mp.load_library(self.path)
        self.mp.new_playlist("teste")
        # playlist: [1, 2, 3]
        self.mp.add_to_playlist(1)
        self.mp.add_to_playlist(2)
        self.mp.add_to_playlist(3)

    def tearDown(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    def test_play_returns_track_at_cursor(self):
        played = self.mp.play()
        self.assertEqual(played.id, 1)

    def test_next_without_up_next_advances_playlist(self):
        self.mp.play()
        played = self.mp.next()
        self.assertEqual(played.id, 2)

    def test_next_with_up_next_takes_from_up_next_first(self):
        self.mp.play()                # toca 1
        self.mp.enqueue(5)            # Up Next: [5]
        self.mp.enqueue(4)            # Up Next: [5, 4]

        played = self.mp.next()       # deve vir da Up Next: 5
        self.assertEqual(played.id, 5)

        played = self.mp.next()       # deve vir da Up Next: 4
        self.assertEqual(played.id, 4)

        played = self.mp.next()       # Up Next vazia -> playlist (2)
        self.assertEqual(played.id, 2)

        played = self.mp.next()       # próxima da playlist (3)
        self.assertEqual(played.id, 3)

    def test_up_next_items_are_consumed_in_FIFO_order(self):
        self.mp.play()
        for tid in [4, 5, 2]:
            self.mp.enqueue(tid)
        order = []
        for _ in range(3):
            order.append(self.mp.next().id)
        self.assertEqual(order, [4, 5, 2])

    def test_up_next_is_empty_after_consumption(self):
        self.mp.play()
        self.mp.enqueue(5)
        self.mp.next()
        # tamanho da Up Next deve ser 0 — funciona com deque, list ou Queue
        try:
            self.assertEqual(len(self.mp.up_next), 0)
        except TypeError:
            self.assertTrue(self.mp.up_next.empty())


# ================================================================
# 4. Histórico: deque com maxlen=20 e descarte FIFO
# ================================================================
class TestHistoryDeque(unittest.TestCase):

    def setUp(self):
        self.tracks = [_mk_track(i) for i in range(1, 31)]  # 30 faixas
        self.path = _write_library(self.tracks)
        self.mp = MediaPlayer()
        self.mp.load_library(self.path)
        self.mp.new_playlist("p")
        for i in range(1, 31):
            self.mp.add_to_playlist(i)

    def tearDown(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    def test_history_is_a_deque_with_maxlen_20(self):
        self.assertIsInstance(self.mp.history, deque)
        self.assertEqual(self.mp.history.maxlen, 20)

    def test_history_records_played_tracks(self):
        self.mp.play()                # toca 1
        self.mp.next()                # toca 2
        self.mp.next()                # toca 3
        self.assertEqual(len(self.mp.history), 3)

    def test_history_drops_oldest_when_exceeding_capacity(self):
        # toca 25 faixas — só as últimas 20 devem permanecer
        self.mp.play()                # toca 1
        for _ in range(24):           # toca 2..25
            self.mp.next()
        self.assertEqual(len(self.mp.history), 20)
        # a faixa 1 não deve mais estar no histórico
        ids_in_history = [self._extract_id(item) for item in self.mp.history]
        self.assertNotIn(1, ids_in_history)
        self.assertIn(25, ids_in_history)

    def _extract_id(self, item):
        # aceita várias formas: Track, dict, tupla (track, ts), etc.
        if isinstance(item, Track):
            return item.id
        if isinstance(item, dict):
            return item.get("id") or item.get("track_id")
        if isinstance(item, (tuple, list)) and len(item) >= 1:
            first = item[0]
            return first.id if isinstance(first, Track) else first
        return getattr(item, "id", item)


# ================================================================
# 5. Smart Shuffle: PriorityQueue por rating
# ================================================================
class TestSmartShuffle(unittest.TestCase):

    def setUp(self):
        # ratings variados — id 1..10 com rating crescente cíclico
        ratings = [5, 3, 1, 4, 2, 5, 3, 1, 4, 2]
        self.tracks = [
            Track(id=i, title=f"T{i}", artist=f"A{i}",
                  duration=200, rating=r, data_adicao="2025-01-01")
            for i, r in enumerate(ratings, start=1)
        ]
        self.path = _write_library(self.tracks)
        self.mp = MediaPlayer()
        self.mp.load_library(self.path)

    def tearDown(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    def test_smart_shuffle_returns_n_tracks(self):
        self.mp.smart_shuffle(5)
        self.assertEqual(len(self.mp.playlist), 5)

    def test_smart_shuffle_orders_by_rating_descending_when_history_empty(self):
        """Sem histórico, a ordem deve respeitar o rating: faixas com
        rating mais alto vêm primeiro."""
        self.mp.smart_shuffle(10)
        ratings = [t.rating for t in self.mp.playlist]
        # cada rating[i] deve ser >= rating[i+1]
        for a, b in zip(ratings, ratings[1:]):
            self.assertGreaterEqual(
                a, b,
                f"Esperava ordem decrescente de rating, obtive {ratings}",
            )

    def test_smart_shuffle_with_n_zero_produces_empty_playlist(self):
        self.mp.smart_shuffle(0)
        self.assertEqual(len(self.mp.playlist), 0)


# ================================================================
# 6. Persistência: save / load round-trip
# ================================================================
class TestSaveLoadRoundTrip(unittest.TestCase):

    def setUp(self):
        self.tracks = [_mk_track(i, rating=(i % 5) + 1) for i in range(1, 11)]
        self.lib_path = _write_library(self.tracks)
        fd, self.state_path = tempfile.mkstemp(suffix=".json")
        os.close(fd)

    def tearDown(self):
        for p in (self.lib_path, self.state_path):
            if os.path.exists(p):
                os.remove(p)

    def test_round_trip_preserves_playlist_up_next_and_history(self):
        mp1 = MediaPlayer()
        mp1.load_library(self.lib_path)
        mp1.new_playlist("rt")
        for i in (3, 7, 1, 4):
            mp1.add_to_playlist(i)
        mp1.enqueue(2)
        mp1.enqueue(5)
        mp1.play()
        mp1.next()  # consome 2 da Up Next
        mp1.save_state(self.state_path)

        # nova instância
        mp2 = MediaPlayer()
        mp2.load_library(self.lib_path)
        mp2.load_state(self.state_path)

        # playlist
        ids1 = [t.id for t in mp1.playlist]
        ids2 = [t.id for t in mp2.playlist]
        self.assertEqual(ids1, ids2)

        # cursor
        cur1 = mp1.playlist.current()
        cur2 = mp2.playlist.current()
        self.assertEqual(
            None if cur1 is None else cur1.id,
            None if cur2 is None else cur2.id,
        )

        # up_next
        un1 = self._upnext_ids(mp1.up_next)
        un2 = self._upnext_ids(mp2.up_next)
        self.assertEqual(un1, un2)

        # histórico
        h1 = [self._extract_id(x) for x in mp1.history]
        h2 = [self._extract_id(x) for x in mp2.history]
        self.assertEqual(h1, h2)

    def _upnext_ids(self, up_next):
        if hasattr(up_next, "queue"):
            seq = list(up_next.queue)
        else:
            seq = list(up_next)
        return [t.id if isinstance(t, Track) else t for t in seq]

    def _extract_id(self, item):
        if isinstance(item, Track):
            return item.id
        if isinstance(item, dict):
            return item.get("id") or item.get("track_id")
        if isinstance(item, (tuple, list)) and len(item) >= 1:
            first = item[0]
            return first.id if isinstance(first, Track) else first
        return getattr(item, "id", item)


if __name__ == "__main__":
    unittest.main()
