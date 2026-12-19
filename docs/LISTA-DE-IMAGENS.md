# Lista de imagens

O app **não depende de nenhuma imagem** para funcionar: ilustrações do vale,
cenas das câmeras (CFTV), mapa e marca da pousada são desenhados em SVG no
próprio código. As pastas abaixo existem para quando você quiser enriquecer o
material com fotos ou artes reais.

| Pasta | Uso sugerido | Tamanho recomendado |
|---|---|---|
| `public/assets/images/hotel/` | fotos da pousada para a página inicial e cardápio | 1600×900 JPG/WebP, < 300 KB |
| `public/assets/images/npcs/` | retratos para o painel do mestre | 600×800 JPG/WebP |
| `public/assets/images/evidence/` | documentos, bilhetes e objetos para mostrar na mesa | 1200 px no maior lado |
| `public/assets/images/cameras/` | quadros reais de CFTV (preto e branco, granulado) | 1280×800 |
| `public/assets/images/interface/` | texturas, logotipos alternativos | livre |

Para usar uma imagem no portal, referencie o caminho relativo
`./assets/images/...` no conteúdo (`src/content/shared` ou `content-src`).
Nunca coloque imagens com spoilers em `public/`: tudo ali é público para
qualquer pessoa com o endereço do site.
