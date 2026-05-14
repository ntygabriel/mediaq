from mediaq.player import MediaPlayer

def run(): # inicia o terminal
    player = MediaPlayer()
    print("mediaq - Sequenciador de Mídia")
    print('Digite "help" para ver os comandos disponíveis.\n')

    while True: # loop infinito para receber os comandos
        try:
            line = input("mediaq> ").strip()
        except (EOFError, KeyboardInterrupt): # Encerra com Ctrl+C
            print("\nAté mais!")
            break

        if not line:
            continue

        parts = line.split() # quebra a frase digitada em uma lista de palavras separado por vírgula
        cmd = parts[0]

        try:
            if cmd == "library": # biblioteca/dicionario das músicas
                if len(parts) < 2:
                    print("Erro: subcomando esperado (load, list).")

                elif parts[1] == "load":
                    if len(parts) < 3:
                        print("Erro: informe o arquivo. Ex: library load library.json")
                    else:
                        n = player.load_library(parts[2])
                        print(f"Biblioteca carregada: {n} faixas.")

                elif parts[1] == "list":
                    by = "id"
                    if "--by" in parts: # checa se o usuario mandou uma ordem especifica
                        idx = parts.index("--by")
                        if idx + 1 < len(parts):
                            by = parts[idx + 1]
                        else:
                            print("Erro: informe o critério após --by.")
                            continue
                    tracks = player.list_library(by=by)
                    for t in tracks:
                        print(f"  [{t.id}] {t}")
                else:
                    print(f"Erro: subcomando desconhecido '{parts[1]}'.")

            elif cmd == "playlist": # comandos da fila principal
                if len(parts) < 2:
                    print("Erro: subcomando esperado (new, add, remove, show).")

                elif parts[1] == "new":
                    if len(parts) < 3:
                        print("Erro: informe o nome. Ex: playlist new minha")
                    else:
                        player.new_playlist(parts[2])
                        print(f'Playlist "{parts[2]}" criada.')

                elif parts[1] == "add":
                    if len(parts) < 3:
                        print("Erro: informe o id da faixa. Ex: playlist add 3")
                    else:
                        player.playlist_add(int(parts[2]))
                        print(f"Faixa {parts[2]} adicionada.")

                elif parts[1] == "remove":
                    if len(parts) < 3:
                        print("Erro: informe a posição. Ex: playlist remove 2")
                    else:
                        player.playlist_remove(int(parts[2]))
                        print(f"Faixa na posição {parts[2]} removida.")

                elif parts[1] == "show":
                    items = player.show_playlist()
                    if not items:
                        print("Playlist vazia.")
                    for pos, track, is_cursor in items:
                        cursor = ">" if is_cursor else " " # desenha a setinha do holofote visualmente
                        print(f"  {cursor} {pos}. {track}")
                else:
                    print(f"Erro: subcomando desconhecido '{parts[1]}'.")

            elif cmd == "play": # tocar
                player.play()

            elif cmd == "next": # pular
                player.next_track()

            elif cmd == "prev": # voltar
                player.prev_track()

            elif cmd == "enqueue": # fila de reprodução
                if len(parts) < 2:
                    print("Erro: informe o id. Ex: enqueue 5")
                else:
                    player.enqueue(int(parts[1]))
                    print(f"Faixa {parts[1]} adicionada à fila Up Next.")

            elif cmd == "queue":
                if len(parts) > 1 and parts[1] == "show":
                    tracks = player.show_queue()
                    if not tracks:
                        print("Fila Up Next vazia.")
                    for i, t in enumerate(tracks, 1):
                        print(f"  {i}. {t}")
                else:
                    print("Erro: use 'queue show'.")

            elif cmd == "history": # exibe a lista do historico
                entries = player.show_history()
                if not entries:
                    print("Histórico vazio.")
                for i, entry in enumerate(entries, 1):
                    print(f"  {i}. {entry['titulo']} — {entry['artista']} [{entry['timestamp']}]")

            elif cmd == "smart-shuffle": # chama a playlist inteligente
                if len(parts) < 2:
                    print("Erro: informe o número de faixas. Ex: smart-shuffle 5")
                else:
                    n = int(parts[1])
                    player.smart_shuffle(n)
                    print(f"Nova playlist gerada com {n} faixas (smart shuffle).")
                    for pos, track, is_cursor in player.show_playlist():
                        cursor = ">" if is_cursor else " "
                        print(f"  {cursor} {pos}. {track}")

            elif cmd == "save": # salva o estado atual no arquivo
                if len(parts) < 2:
                    print("Erro: informe o arquivo. Ex: save estado.json")
                else:
                    player.save(parts[1])
                    print(f"Estado salvo em '{parts[1]}'.")

            elif cmd == "load": # recria o player lendo o arquivo salvo
                if len(parts) < 2:
                    print("Erro: informe o arquivo. Ex: load estado.json")
                else:
                    player.load(parts[1])
                    print(f"Estado carregado de '{parts[1]}'.")

            elif cmd == "help":
                print("""
Comandos disponíveis:
  library load <arquivo>      — carrega biblioteca (JSON)
  library list [--by rating|titulo|artista] — lista faixas
  playlist new <nome>         — cria nova playlist
  playlist add <id>           — adiciona faixa à playlist
  playlist remove <pos>       — remove faixa da posição
  playlist show               — exibe playlist
  play                        — toca faixa atual
  next                        — próxima faixa (Up Next tem prioridade)
  prev                        — faixa anterior
  enqueue <id>                — adiciona à fila Up Next
  queue show                  — exibe fila Up Next
  history                     — exibe histórico
  smart-shuffle <n>           — gera playlist inteligente com n faixas
  save <arquivo>              — salva estado
  load <arquivo>              — carrega estado
  quit                        — encerra
                """)

            elif cmd == "quit":
                print("Até mais!")
                break

            else:
                print(f"Erro: comando desconhecido '{cmd}'. Digite 'help' para ajuda.")

        # impede o programa de fechar na sua cara (crash) se voce digitar algo errado
        except ValueError as e:
            print(f"Erro: {e}")
        except FileNotFoundError as e:
            print(f"Erro: arquivo não encontrado — {e}")
        except Exception as e:
            print(f"Erro inesperado: {e}")