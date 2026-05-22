class Track:
    def __init__(self, id:int, title:str, artist:str, duration:int, rating:int, data_adicao:str):
        self.id = id
        self.title = title
        self.artist = artist
        self.duration = duration
        self.rating = rating
        self.data_adicao = data_adicao
        
    def duration_formatada(self):
        minutos = self.duration // 60
        segundos = self.duration % 60

        return f"{minutos}:{segundos:02d}"
    
    def __str__(self):
        return f"{self.title} - {self.artist} ({self.duration_formatada()})"
    
