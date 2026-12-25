# Vídeos do Papai

Página da família com os vídeos do Papai: https://paulopbichara.github.io/videos-do-papai/

`index.html` é um arquivo único (HTML, CSS, JavaScript e miniaturas embutidas). Ele funciona publicado no GitHub Pages e também aberto direto do computador.

## Arquivos

| Arquivo | Para que serve |
|---|---|
| `videos.json` | A lista dos vídeos que aparecem na página. É aqui que se adicionam vídeos. |
| `retrato.txt` | O texto da seção "Quem ele é nos vídeos", um parágrafo por bloco (separados por linha em branco). |
| `thumbs/` | As miniaturas 16:9 (960×540). |
| `template.html` | O modelo da página (visual e funções). |
| `build.py` | Gera `index.html` a partir dos arquivos acima. |
| `tools/thumb.sh` | Cria uma miniatura 16:9 a partir de um quadro do vídeo (fundo desfocado nas laterais quando o vídeo é 4:3). |

## Adicionar vídeos

1. Crie a miniatura a partir de um quadro em que o Papai aparece bem:
   ```
   ffmpeg -ss 00:01:23 -i video.mp4 -frames:v 1 quadro.jpg
   tools/thumb.sh quadro.jpg thumbs/9.jpg
   ```
   (o terceiro argumento opcional desloca o quadro para a esquerda ou direita, de 0 a 1).
2. Copie um bloco de `videos.json` e ajuste os campos:
   - `id`: identificador único, sem espaços nem acentos (usado no link direto, por exemplo `#portugal-2008`).
   - `title`: título mostrado.
   - `date`: `"AAAA-MM-DD"`, `"AAAA-MM"`, `"AAAA"` ou `null` (aparece "Sem data").
   - `category`: por exemplo `"Pregações"`, `"Família"`, `"Viagens"`. Categorias novas aparecem sozinhas no filtro.
   - `people`: lista de pessoas, usada no filtro "Pessoa" e na busca.
   - `tags`: assuntos, passagens bíblicas e palavras que a busca deve encontrar.
   - `desc`: descrição curta.
   - `note`: observação opcional (pode omitir).
   - `chapters`: lista de `{"t": segundos, "label": "texto"}` (pode ser `[]`).
   - `token`: o código do link público de visualização do OneDrive (último trecho do link `/:v:/g/personal/.../TOKEN`). O link para assistir no OneDrive e o link para baixar são montados a partir dele.
   - `size`: tamanho do arquivo em bytes (aparece no botão Baixar).
   - `duration`: duração em segundos.
   - `durationLabel`: opcional, só se o tempo mostrado precisar ser diferente do calculado.
   - `thumb`: caminho da miniatura, por exemplo `"thumbs/9.jpg"`.
3. Gere a página: `python3 build.py`
4. Publique: `git add -A && git commit -m "Adiciona vídeos" && git push`

Não coloque arquivos de vídeo no repositório.

## Texto "Quem ele é nos vídeos"

Edite `retrato.txt` (um parágrafo por bloco, separados por uma linha em branco) e rode `python3 build.py`.

## Lista "Vídeos já verificados"

Fica em `inventory.json`, separada de `videos.json`. Cada linha tem só texto:

```json
{"name": "Nome do arquivo", "folder": "Pasta curta", "length": "12:34", "checked": "assistido inteiro", "result": "Papai aparece", "date": "25/12/2026"}
```

- `checked`: "assistido inteiro", "imagens do vídeo todo" ou "só uma parte".
- `result`: "Papai aparece", "não aparece" ou "a confirmar".
- Campos que não se sabe podem ser omitidos ou ficar vazios (`""`); eles aparecem em branco.
- Linhas com o nome "Nome reservado 1", "Nome reservado 2" etc. aparecem com um pequeno cadeado.
- A lista é só texto: não coloque links, miniaturas, ids do OneDrive, caminhos completos nem códigos de compartilhamento. O `build.py` recusa esses campos.
- A lista só é montada quando alguém abre o bloco, e mostra 200 linhas por vez, então continua leve com milhares de linhas.

Depois de editar, rode `python3 build.py` e publique.
