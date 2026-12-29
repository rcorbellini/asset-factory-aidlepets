"""os `pontos` da receita: onde fica, em cada pintura, o que se mexe ou o que a página precisa achar. Medidos com grade.py. uso: pontos.py"""
import sys; sys.path.insert(0, 'itens')
from monta import receita, escreve
P = {
 'forno': {'fogo': [26, 42, 39, 56], 'luz': [32, 50], 'chamine': [44, 9]},
 'rede': {'lona': [12, 20, 52, 55]},
 'ervas': {'folhas': [15, 14, 48, 38]},
 'braseiro': {'fogo': [23, 15, 43, 38]},
 'aquario': {'agua': [17, 20, 47, 36], 'brilho': [18, 17, 27, 28]},
 'bonsai': {'copa': [32, 24]},
 'pararaios': {'ponta': [30, 3], 'vidro': [30, 17]},
 'lanterna': {'vidro': [33, 11, 44, 30], 'luz': [38, 20]},
 'fonte': {'jato': [17, 15, 46, 34], 'agua': [13, 32, 51, 41], 'queda': [[18, 35], [43, 34]]},
 'horta': {'folhas': [3, 1, 61, 30]},
 'balanco': {'assento': [16, 13, 47, 49]},
 'boneco': {'pe': 56, 'alvo': [32, 34]},
 'musica': {'bailarina': [27, 32, 38, 46], 'notas': [34, 26]},
 'pomar': {'copa': [8, 0, 57, 38], 'frutos': [[18, 22], [29, 19], [41, 22], [47, 28], [17, 33]]},
 'juventude': {'gota': [29, 0, 36, 10], 'jato': [21, 14, 43, 38], 'agua': [13, 32, 52, 44], 'luz': [32, 36], 'queda': [[22, 38], [41, 38]]},
 'observatorio': {'janela': [40, 39], 'lente': [56, 4]},
 'nuvem': {'estrelas': [[51, 35], [12, 24], [41, 19]]},
 'relicario': {'ovo': [10, 0, 27, 22], 'placa': [15, 41, 22, 49]},
 'maquina': {'manivela': [29, 74, 6], 'boca': [30, 84]}, 'capsula': .58,
}
if __name__ == '__main__': r = receita(); r['pontos'] = {**{k: v for k, v in r['pontos'].items() if k in ('abertura', 'chocadeira')}, **P}; escreve(r); print(list(P))
