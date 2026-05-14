class Track:
    def __init__(self, id:int, titulo:str, artista:str, duracao:int, rating:int, data_adicao:str):
        self.id = id
        self.titulo = titulo
        self.artista = artista
        self.duracao = duracao
        self.rating = rating
        self.data_adicao = data_adicao
        
    def duracao_formatada(self):
        minutos = self.duracao // 60
        segundos = self.duracao % 60

        return f"{minutos}:{segundos:02d}"
    
    def __str__(self):
        return f"{self.titulo} - {self.artista} ({self.duracao_formatada()})"
    
