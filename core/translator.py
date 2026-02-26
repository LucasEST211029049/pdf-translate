# core/translator.py
import fitz
from deep_translator import GoogleTranslator
import os
import re
import logging
from typing import Callable
from core.config import Config  # Importa as configurações

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


class PDFTranslatorService:
    """Classe responsável EXCLUSIVAMENTE por processar e traduzir o PDF."""

    def __init__(self, idioma_origem: str, idioma_destino: str):
        self.tradutor = GoogleTranslator(source=idioma_origem, target=idioma_destino)

    @staticmethod
    def is_math_block(text: str) -> bool:
        """Detecta se o bloco é uma fórmula matemática ou código."""
        if not text.strip(): return False
        clean_text = text.replace(" ", "").lower()
        if not clean_text: return False

        math_count = sum(1 for char in clean_text if char in Config.MATH_SYMBOLS)

        if (math_count / len(clean_text) > 0.4) or re.search(r"\\[a-zA-Z]+", text):
            return True
        if "=" in text and len(text) < 25:
            return True
        return False

    def traduzir_arquivo(self, input_pdf: str, callback_progresso: Callable, callback_conclusao: Callable,
                         callback_erro: Callable):
        """Método principal de tradução que aceita callbacks para avisar a interface."""
        dir_nome = os.path.dirname(input_pdf)
        base_nome = os.path.splitext(os.path.basename(input_pdf))[0]
        output_pdf = os.path.join(dir_nome, f"{base_nome}_traduzido.pdf")

        try:
            doc = fitz.open(input_pdf)
            total_paginas = len(doc)
            novo_pdf = fitz.open()

            for i, pagina in enumerate(doc):
                # Avisa a interface sobre o progresso
                progresso = ((i + 1) / total_paginas) * 100
                callback_progresso(progresso, f"Processando página {i + 1} de {total_paginas}...")

                nova_pagina = novo_pdf.new_page(width=pagina.rect.width, height=pagina.rect.height)
                nova_pagina.show_pdf_page(pagina.rect, doc, i)

                blocos = pagina.get_text("blocks")

                for bloco in blocos:
                    x0, y0, x1, y1, texto, _, tipo = bloco
                    texto = texto.strip()

                    if tipo != 0 or not texto or self.is_math_block(texto):
                        continue

                    try:
                        texto_traduzido = self.tradutor.translate(texto)
                        rect = fitz.Rect(x0, y0, x1, y1)
                        nova_pagina.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))

                        tamanho_fonte = Config.MAX_FONT_SIZE
                        while tamanho_fonte > Config.MIN_FONT_SIZE:
                            res = nova_pagina.insert_textbox(
                                rect, texto_traduzido, fontsize=tamanho_fonte, fontname="helv", align=0
                            )
                            if res >= 0:
                                break
                            nova_pagina.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
                            tamanho_fonte -= 0.5

                    except Exception as e:
                        logging.warning(f"Erro ao traduzir bloco de texto: {e}")
                        continue

            novo_pdf.save(output_pdf)
            novo_pdf.close()
            doc.close()

            # Avisa a interface que acabou
            callback_conclusao(output_pdf)

        except Exception as e:
            logging.error(f"Erro crítico no processamento do PDF: {e}")
            callback_erro(str(e))