# Campanha editorial orgânica

Três Pins em português para divulgar o e-book [Como Investir em Imóveis Usando IA](https://books.apple.com/br/book/como-investir-em-im%C3%B3veis-usando-ia/id6821011040) na Apple Books Brasil. Cada Pin apresenta uma ideia que o leitor pode usar antes de visitar um imóvel.

| Tema | Arte para Pinterest |
|---|---|
| Comparar dois imóveis | [Abrir PNG](artes/comparar-dois-imoveis.png) |
| Identificar suposições da IA | [Abrir PNG](artes/dado-ou-suposicao.png) |
| Levantar despesas além do preço | [Abrir PNG](artes/custo-do-imovel.png) |

A [fila de divulgação](fila.csv) contém título, legenda, imagem e link de compra de cada peça. Os arquivos desta pasta documentam o material preparado. A confirmação de publicação é o ID devolvido pelo Pinterest ou o comprovante do agendador.

## Preparar uma campanha

As artes e a fila já estão prontas. Para uma nova campanha, edite `campanha.json` e execute `python3 gerar.py` com Pillow e as fontes DejaVu Sans e DejaVu Serif instaladas. Ao adaptar para outro idioma ou outra loja, ajuste também o rodapé da arte. Use um identificador único por peça.

## Entrega no Pinterest

Use a fila com um agendador conectado ao perfil editorial ou publique diretamente com o script desta pasta. Escolha uma via de envio por campanha para evitar repetição entre sistemas.

```sh
python3 publicar.py comparar-dois-imoveis
```

O comando acima faz uma prévia local. Para publicar, a conta precisa de acesso de escrita à API do Pinterest e de uma pasta de destino. Configure `PINTEREST_ACCESS_TOKEN` e `PINTEREST_BOARD_ID` no ambiente privado e acrescente `--publicar`. Cada execução atende uma peça. O script usa apenas a biblioteca padrão do Python para o envio. [Documentação do Pinterest](https://developers.pinterest.com/docs/work-with-organic-content-and-users/create-boards-and-pins/)

O histórico em SQLite fica em `~/.campanha-editorial`. Para execução agendada, use um diretório persistente em `CAMPANHA_STATE_DIR` e compartilhe-o entre execuções. Se a resposta da rede for inconclusiva, a peça fica reservada para conferência no perfil. Essa reserva evita envios duplicados.

## Acompanhar resultados

Registre a URL do Pin publicado. Observe impressões, salvamentos e cliques de saída por Pin. Compare com vendas informadas pela loja no período e só atribua uma venda à peça quando houver rastreamento compatível.

O código segue a licença MIT do repositório. A campanha aponta para a edição comercial do livro.
