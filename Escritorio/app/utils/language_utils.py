from app.config.translations import TRANSLATIONS

class LanguageService:
    @staticmethod
    def get_text(key, idioma_seleccionado):

        codigos = {
            "Español": "es",
            "Inglés": "en",
            "English": "en"
        }
        
        code = codigos.get(idioma_seleccionado, "es")
        
        diccionario = TRANSLATIONS.get(code, {})
        
        return diccionario.get(key, key)