# Simulador do surgimento da civilização

[English](README.md) | **Português**

Documento vivo. Quando uma decisão mudar, atualize a seção correspondente e adicione uma linha ao [registro de decisões](#registro-de-decisões). Atualize também a versão em inglês: o CI falha se um commit alterar apenas uma delas.

## 1. Conceito

Jogo sandbox de simulação econômica e territorial sobre a formação da civilização a partir das relações de poder entre indivíduos autônomos.

A sociedade começa sem propriedade territorial reconhecida, preços institucionalizados, governantes ou trabalhadores subordinados. Essas estruturas surgem das interações entre os humanos e da distribuição dos recursos.

O jogador não é um humano nem representa uma civilização. É uma entidade observadora que pode flutuar pelo mapa e acompanhar a simulação.

O primeiro escopo é econômico e territorial. Sistemas políticos mais sofisticados ficam para versões posteriores.

## 2. Mundo e recursos

O mundo é bidimensional, com terrenos e objetos organizados em uma grade de tiles.

| Recurso | Utilidade inicial |
| --- | --- |
| Pedra | Fabricação de lanças e outros objetos. |
| Madeira | Fabricação de lanças e outros objetos. |
| Trigo | Plantio e produção de alimentos. |
| Água | Hidratação e produção. |
| Pão | Alimento produzido a partir do trigo. |

Os humanos têm fome e sede, portanto precisam obter recursos regularmente.

A lança é a primeira arma e exige pedra e madeira para ser produzida. Seu surgimento introduz uma assimetria de poder entre os indivíduos.

O trigo e as árvores possuem estágios de crescimento representados por sprites.

## 3. Surgimento da propriedade e do comércio

### 3.1. Estado inicial

Os humanos são livres para obter recursos. Não existem governantes, fronteiras ou uma instituição responsável pelos preços.

### 3.2. Primeiro governante

1. A percebe que nenhum outro indivíduo possui uma arma.
2. A obtém pedra e madeira e fabrica uma lança.
3. A reivindica uma área ao redor de uma fonte de pedra, inicialmente com dimensões propostas de 10 × 10 tiles.
4. A impõe que uma unidade de seu recurso vale cinco unidades de qualquer recurso livre.

O direito territorial surge, inicialmente, da capacidade de impor uma reivindicação pela força.

### 3.3. Equilíbrio de poder

1. B realiza trocas com A para obter os materiais necessários à fabricação de sua própria lança.
2. B reivindica uma área ao redor de uma fonte de madeira.
3. A e B passam a reconhecer seus respectivos territórios.
4. Seus recursos passam a ter o mesmo valor entre si, enquanto os recursos sem governante continuam valendo cinco vezes menos.

Exemplo de valores relativos antes da instituição econômica:

| Situação | Pedra | Madeira | Trigo | Água |
| --- | ---: | ---: | ---: | ---: |
| Nenhum governante | 1 | 1 | 1 | 1 |
| A governa a pedra | 5 | 1 | 1 | 1 |
| B governa a madeira | 5 | 5 | 1 | 1 |
| C governa o trigo | 5 | 5 | 5 | 1 |
| D governa a água | 5 | 5 | 5 | 5 |

Esses valores representam relações de escambo, não uma moeda.

A igualdade entre indivíduos armados limita abusos unilaterais, mas não elimina tentativas de obter vantagens nas negociações.

### 3.4. Interdependência

C precisa negociar com A e B para obter uma lança e pode reivindicar a área do trigo. D pode seguir o mesmo processo e reivindicar a água.

| Governante | Recurso controlado | Dependência criada |
| --- | --- | --- |
| A | Pedra | Fabricação de armas. |
| B | Madeira | Fabricação de armas. |
| C | Trigo | Alimentação. |
| D | Água | Hidratação. |

A e B precisam respeitar seus interesses recíprocos para continuar obtendo os materiais de fabricação de armas. Ambos também dependem de C para alimentação e de D para hidratação.

O poder não elimina as necessidades materiais dos governantes.

## 4. Trabalho e proteção

Indivíduos desarmados podem estabelecer relações de dependência com indivíduos armados.

- Um governante oferece proteção em troca de trabalho.
- Os trabalhadores participam da extração ou produção de recursos.
- O governante controla os recursos produzidos pelos trabalhadores.
- Os trabalhadores passam a depender do acesso aos recursos necessários à sobrevivência.

A hierarquia surge dessas relações, sem que os humanos precisem começar com classes sociais predefinidas.

## 5. Primeira instituição econômica

Enquanto um governante ainda consegue impor preços aos outros, não há necessidade de instituição. Quando os preços impostos pela força passam a recair sobre os próprios governantes e o poder entre eles se equilibra, os governantes que ganhariam com preços por escassez estabelecem a primeira instituição econômica, se forem fortes o bastante para impô-la aos que perderiam. A escassez é um critério "imparcial" que interessa aos fundadores mais fortes.

Sua função é determinar os valores dos recursos com base na escassez, substituindo os preços arbitrários definidos pela força.

Trata-se do primeiro **sistema imparcial** da sociedade: o valor de um recurso não depende da identidade ou posição de seu proprietário, mas de um critério impessoal.

A instituição não torna a sociedade igualitária. Os governantes continuam controlando seus territórios e restringem o acesso dos trabalhadores à pedra e à madeira para impedir que adquiram armas e reivindiquem propriedades.

A imparcialidade da precificação e a desigualdade das regras de propriedade coexistem.

A fórmula de precificação está descrita na seção 9, em Instituição econômica.

## 6. Processamento e monopólios

O governante do trigo pode vender apenas pão em vez de trigo, preservando o controle sobre a produção agrícola.

- O trigo pode ser plantado e utilizado na produção de alimentos.
- O pão é um bem de consumo que não permite reproduzir a plantação.
- Outros governantes e trabalhadores dependem do abastecimento de alimentos enquanto não tiverem acesso ao trigo.

Isso introduz a distinção entre matéria-prima e produto processado, bem como a primeira cadeia produtiva alimentar.

O monopólio não existe desde o início: é uma reação. No começo, o governante do trigo negocia trigo como qualquer outro recurso. Ele só passa a negociar pão depois que um humano de outro território usa trigo para plantar. A partir desse ponto, todos passam a negociar pão no lugar do próprio trigo.

O trigo cru continua sendo alimento, como na vida real: o grão é comestível, apenas duro e pouco digerível.

## 7. Desobediência e mudanças territoriais

E, trabalhador de C, e F, trabalhador de D, podem negociar clandestinamente, ocultar pedra e madeira, obter armas e tentar assumir o controle de um dos recursos.

As restrições estabelecidas pelos governantes são regras sociais, não impossibilidades físicas.

A simulação deve distinguir:

- **Leis do mundo:** determinam o que os indivíduos são fisicamente capazes de fazer.
- **Leis da sociedade:** determinam o que os indivíduos podem fazer sem contrariar as regras vigentes.

O reconhecimento de novos proprietários e as consequências das disputas territoriais fazem parte da evolução econômica do mundo. Interesses políticos mais complexos podem ser implementados posteriormente.

## 8. Direção artística e sprites

Pixel art minimalista em perspectiva superior, com tiles de 16 × 16 pixels como padrão proposto, cores naturais pouco saturadas e silhuetas simples.

Terrenos e objetos são representados separadamente. Sprites de objetos, entidades e efeitos utilizam transparência para serem sobrepostos ao terreno.

Os sprites ficam em `assets/sprites/`, em PNG com transparência. Spritesheets são horizontais, com frames de mesma largura.

| Asset | Estado | Função |
| --- | --- | --- |
| `terrain/grass.png` | Criado | Terreno natural. |
| `terrain/dirt.png` | Criado | Terra exposta. |
| `terrain/water.png` | Criado, animado | Terreno e fonte de água; 16 frames de 16 × 16. |
| `effects/rain.png` | Criado, animado | Efeito de impacto de gotas; 4 frames de 16 × 16. Enquanto chove, o mundo escurece, como sob uma camada preta de 20% de opacidade, em 3 segundos do tempo do mundo, e clareia no mesmo tempo quando para; o HUD, os painéis, o brilho do humano em foco e o observador ficam como estão. |
| `effects/rain_fall.png` | Criado, animado | A chuva caindo: a folha da água com cada quadro girado 90 graus para a direita, fundo transparente e os riscos na cor mais escura da água; 16 quadros de 16 × 16, cada um durando 0,08 segundo. Repetida sobre o mundo tile a tile, presa a ele, e tão visível quanto o mundo está escuro, então vem e vai com o escurecimento; os respingos caem por cima. |
| `effects/snow.png` | Criado, animado | A neve caindo no Natal: a folha da chuva com um único pixel branco no meio de cada risco, o terceiro dos 5; 16 quadros, cada um durando 0,25 segundo, desenhada como a da chuva, sem respingos. |
| `resources/stone.png` | Criado | Pedra. |
| `resources/tree.png` | Criado, com estágios | Fonte renovável de madeira; 6 estágios de 16 × 32. |
| `resources/wheat.png` | Criado, com estágios | Fonte de trigo; 3 estágios de 16 × 16. |
| `items/spear.png` | Criado | Lança, segurada de lado pela mão. Em pé, de frente ou de costas, é a mesma arte girada no tamanho da tela, na mão da lança de quem a segura, a 2 pixels do centro; depois, o que a cobre é desenhado de novo por cima: o corpo de quem a segura de costas e o que está na frente. De perfil, uma lança na mão do lado de lá é desenhada antes do corpo, que a cobre em parte. Metade dos primeiros humanos é canhota, sorteada à parte dos sorteios do mundo, como os tons, então nunca muda uma história; o filho de pais com a mesma mão a tem também, e o de pais diferentes tem qualquer uma, meio a meio. |
| `characters/observer.png` | Criado, com direções | Entidade observadora branca e abstrata; 4 frames de 16 × 16 (baixo, esquerda, direita, cima). |
| `characters/human/adult/male.png` | Pronto, com direções e passos | Um homem adulto; 3 × 3 quadros de 16 × 16: linhas de frente, para a direita e de costas, colunas parado e dois passos (vistos de costas, a outra perna primeiro), cada passo mostrado por 0,2 s enquanto anda. Para a esquerda é para a direita espelhado. Quatro cores são pintadas para cada humano: a camiseta branca, (255, 255, 255), na cor do território (o próprio, o do governante ou, para um herdeiro, mesmo criança, a terra que vai herdar), branca para os livres; a pele, (235, 217, 118), e o cabelo, (119, 95, 74), nos seus tons; e o contorno, (40, 40, 40), branco em foco. Cada humano tem um de seis tons de pele e um de seis tons de cabelo, do mais claro ao mais escuro: os primeiros humanos sorteiam os seus, e um filho sorteia cada um entre os dos pais; os sorteios são próprios, da semente e do número do humano, e não mudam nenhuma história. Um mapa os guarda. Os tons estão em `src/rendering/sprites.py`, os sorteios em `src/simulation/agents/appearance.py`. |
| `characters/human/adult/female/female.png` | Pronto, com direções e passos | Uma mulher adulta, no mesmo arranjo e pintura de `male.png`. |
| `characters/human/adult/female/pregnant.png` | Pronto, com direções e passos | Uma mulher grávida, mostrada da gravidez ao parto; no mesmo arranjo e pintura de `male.png`. |
| `characters/human/child/male.png` | Pronto, com direções e passos | Um menino, no mesmo arranjo e pintura dos adultos; menor, com os pés na última linha, como os de um adulto. |
| `characters/human/child/female.png` | Pronto, com direções e passos | Uma menina, no mesmo arranjo e pintura de `child/male.png`. |
| `items/bread.png` | Pendente | Produto alimentar recém-proposto. |
| `objects/flag.png` | Criado | Bandeira no centro de um território cujo estoque ainda não foi construído; o pano branco assume a cor do território. 16 × 16. |
| `objects/market.png` | Criado | O prédio da instituição enquanto define os preços pela escassez, o mercado: uma casa de madeira com telhado de tábuas, uma porta e duas janelas; 3 × 3 tiles, 48 × 48. |
| `objects/bank.png` | Pendente | O mesmo prédio depois que a instituição assume o crédito, o banco; 48 × 48, sobre a base do mercado, para ser lido como o mesmo prédio ampliado. Enquanto não existir, mostra-se o mercado. |
| `objects/store.png` | Criado | O estoque construído de um território, 2 × 2 tiles; a bandeira no telhado faz parte do sprite, e o pano branco dela assume a cor do território. 32 × 32. |
| `objects/grave.png` | Criado | Túmulo deixado onde um humano morreu; 16 × 16. Um por tile: se o tile não estiver vazio, no vazio mais próximo (terra seca, sem recurso e sem túmulo). Trigo plantado sobre um túmulo cresce duas vezes mais rápido e, quando amadurece, gasta o túmulo: ele desaparece. O que o humano carregava fica nele até ser retirado. |
| `objects/wood_pile.png` | Criado | Madeira empilhada para uma construção; 3 quadros de 16 × 16, mostrados a partir de um quarto, de metade e de três quartos do custo, e nada abaixo de um quarto: para uma loja (20 de madeira), com 5, 10 e 15, na bandeira; para a instituição (45), com 12, 23 e 34, onde a construção vai subir. |

O número de estágios de crescimento em `src/simulation/world/resources.py` deve ser igual ao número de frames do spritesheet do recurso. Sprites mais altos que um tile, como as árvores, crescem para cima a partir da base do tile.

### Sugestões visuais

- Renderização sem interpolação (nearest neighbor).
- Água com deslocamento horizontal de um pixel por frame e animação sincronizada entre tiles; intervalo inicial sugerido de 200 ms.
- Gotas de chuva com animações independentes, posições e momentos de início variados.
- Lança renderizada separadamente do humano quando equipada.
- Fronteiras representadas por contornos coloridos e/ou preenchimentos semitransparentes gerados pelo motor gráfico.

## 9. Estrutura técnica

Python com pygame-ce, como os outros projetos. A lógica da simulação fica separada da renderização e da interface: nada em `src/simulation/` importa pygame, o que permite testar o mundo sem ambiente gráfico (`python scripts/test.py`, que roda um arquivo de teste por processador de cada vez; `python -m unittest` roda os mesmos testes um depois do outro). O jogo acha os próprios arquivos a partir de um lugar só, `src/resources.py`: a pasta do projeto ou, num executável gerado, a pasta onde ele os descompacta. Um teste que roda um mundo inteiro roda pelo menos os primeiros 20 minutos, para a história ter tempo de acontecer. Os requisitos guardam versões exatas e seus hashes, e o CI confere o código com o ruff: nomes, a documentação do que é público, exceções silenciosas e formato, como pede o [conventions](https://github.com/felipe-coletti/conventions).

```text
project/
├── assets/
│   └── sprites/
│       ├── terrain/
│       ├── resources/
│       ├── characters/
│       ├── items/
│       └── effects/
├── src/
│   ├── settings.py
│   ├── game.py
│   ├── simulation/
│   │   ├── world/
│   │   ├── agents/
│   │   └── humanity/
│   │       ├── territory/
│   │       ├── economy/
│   │       └── institutions/
│   ├── rendering/
│   └── interface/
├── design/
├── tests/
└── main.py
```

O mundo é gerado a partir de uma semente: a mesma semente sempre produz o mesmo mundo. Água e terra formam manchas irregulares; árvores, pedras e trigo aparecem em aglomerados, com o trigo perto da água. Todo tipo de recurso aparece pelo menos uma vez, porque cada um é a base de um futuro território.

### Humanos

Por enquanto, os humanos apenas sobrevivem. Saciedade e hidratação começam em 100 e caem com o tempo; chegar a 0 mata. Em 55 ou menos, o humano come trigo ou bebe água do inventário; se não tiver, vai coletar, pelo caminho mais curto, contornando a água. Quando nada é urgente, mantém uma reserva de 2 águas e 2 trigos, mais uma de cada para cada criança que cria; fora isso, vagueia e descansa. O que carrega além da reserva, come e bebe até encher, e o que passa de 100 se perde; no Natal, come só a unidade que cabe inteira. Guarda o que tem de pagar: nada além da reserva é comido enquanto junta o necessário para comprar algo ou vai comprar, nem o trigo que leva para plantar; devendo a um armazém, só come enquanto o que sobra ainda paga a dívida aos preços do dia, a menos que desobedeça. Enquanto um item está caro, com o preço acima do de base (1 para um recurso, os ingredientes para um produto), quem pode vendê-lo guarda a sobra para vender; depois do monopólio do pão, governantes e trabalhadores não podem vender trigo, então o comem, e só o trabalhador desobediente o guarda, para contrabandear. O que um trabalhador carrega para o armazém fica à parte e nunca é comido. Em 16 sementes de uma hora: 310 vivos em vez de 254, 216 nascimentos em vez de 103, 98 mortes em vez de 41, 23 conflitos em vez de 19 e 1639 trocas em vez de 735. Comer até encher sem pesar o preço tinha dado 401 nascimentos e 217 mortes. Toda escolha aleatória vem da semente do mundo, então a mesma semente repete a mesma história.

Ainda não há escassez: com 12 humanos, comida e água sobram e ninguém morre. A pressão virá dos territórios reivindicados. Os números estão em `src/simulation/agents/common.py`; o humano está em `human.py` e o seu comportamento é dividido por assunto nos módulos ao lado: necessidades (needs), trocas (trading), trabalho (labor), governo (ruling), poder (power), desobediência (defiance), ações (actions), conhecimento (knowledge) e família (family).

### O que os humanos sabem

Um humano sabe só o que vê e o que lembra. Ele vê um retângulo em volta de si, como está no momento: até 40 tiles à frente, para onde está virado, 20 para cada lado e 10 para trás. Todos nascem virados para o sul, e só mudam de direção andando. Do que saiu da vista, ele lembra cada recurso como o viu pela última vez, e espera que uma planta verde amadureça no tempo que ela leva; uma colheita que não viu, ele só descobre ao rever o lugar. Ninguém começa sabendo nada além da própria vista.

Recursos, água e terra para reivindicar são buscados entre o que ele conhece; lojas e territórios depois de ver a bandeira ou a loja, além do próprio e do de seu governante; devedores, vendedores de sementes e parceiros de troca secreta só enquanto estão à vista. Um desafiante segue o rival enquanto o vê e, fora disso, vai à loja do rival, desistindo se ele não estiver lá. O que há nas lojas, os preços e o crédito ainda são sabidos por todos.

Um humano livre, sem terra e sem governante, vive onde nasceu, vagando perto dali. A escassez lá é uma média móvel, em 600 segundos, do tempo que ele passa indo buscar comida ou água a mais de 20 tiles de casa; a partir de 0,35 não há o bastante lá, e a casa deixa de ser casa: ele vaga por onde estiver. Depois de 300 segundos sem casa, ou de 300 segundos seguidos a mais de 6 tiles dela, a casa passa a ser o último lugar onde esteve bem alimentado (saciedade e hidratação em 70 ou mais). Medido ainda com os recursos fixos, em 16 sementes de uma hora cada, casas foram perdidas de 0 a 10 vezes por mundo; as mortes foram de 70 para 105, quase todas num mundo, a semente 8, onde a história mudou na única casa perdida e a população chegou a 48 com 23 plantas de trigo: uma fome que nada impedia então.

Com uma necessidade, o humano só vai a uma fonte que conhece se a necessidade durar a caminhada, o tempo de coletar (2 segundos para trigo, 1 para água) e mais um segundo (`ARRIVAL_SPARE`); comer e beber não levam tempo, e para um estoque só conta o segundo. A mesma folga vale quando uma caminhada confere a outra necessidade. Se a necessidade não durar, explora, andando até o lugar mais próximo que nunca viu, ou vai mesmo assim se já viu o mapa inteiro. Bem alimentado (saciedade e hidratação em 70 ou mais) e sem nada para fazer, explora com chance igual à sua ambição; fora isso, vaga a até 5 tiles de casa: a loja do governante, a própria ou onde nasceu. Os números estão em `knowledge.py`.

### Coleta e inventários

São leis do mundo: dizem o que um tile rende, não quem pode pegar. Os números estão em `src/simulation/world/gathering.py`, `src/simulation/world/resources.py` e `src/simulation/humanity/economy/inventory.py`.

| Item | Fonte | Trabalho | Rendimento | Renovação |
| --- | --- | ---: | ---: | --- |
| Água | Tile ao lado da água | 1 s | 2 | Nunca acaba. |
| Trigo | Trigo maduro | 2 s | 2 | A planta volta ao primeiro estágio. |
| Pedra | Pedra | 3 s | 1 | Cada pedra tem 8 unidades e depois some. |
| Madeira | Árvore madura | 4 s | 3 | A árvore volta ao primeiro estágio. |

Um humano carrega até 10 unidades, quaisquer que sejam os itens, e fica parado enquanto coleta. Com o inventário cheio, comida e água são consumidas na hora. Ninguém coleta pedra ou madeira ainda: elas passam a importar quando alguém quiser uma lança.

### Fabricação e plantio

Também são leis do mundo (`src/simulation/world/crafting.py` e `src/simulation/world/farming.py`). Quem tiver os insumos pode fabricar o produto, onde estiver, parado enquanto trabalha.

| Produto | Insumos | Trabalho |
| --- | --- | ---: |
| Lança | 1 pedra + 1 madeira | 5 s |
| Pão | 1 trigo + 1 água | 3 s |

Plantar consome um trigo e cria um pé de trigo no primeiro estágio, em grama ou terra livre. O pão não pode ser plantado.

| Alimento | Restaura |
| --- | ---: |
| Pão | 50 de saciedade |
| Trigo cru | 30 de saciedade |
| Água | 40 de hidratação |

Os humanos comem pão antes do trigo cru e transformam trigo em pão sempre que sobra pelo menos uma água depois, então a maior parte do trigo vira pão. Lanças são feitas por quem quer reivindicar território, e o trigo é plantado por governantes (veja Monopólio do pão). Um humano com uma lança é desenhado com ela ao lado.

Para conseguir comida ou água, um humano pega do próprio estoque ou do estoque do governante se chegar a ele antes de a necessidade acabar, depois coleta onde pode, depois compra, e só então vai a um estoque longe demais. Quando está com fome e todo trigo que pode colher ainda está verde, ele pesa se vale esperar: se a planta verde mais perto amadurece, contando a caminhada até ela, antes de ele conseguir chegar à loja mais perto que vende comida, ele vai até a planta, espera ao lado e colhe assim que amadurece. Se outro colhe primeiro, ele pesa de novo com o que sobrou. Senão, vai à loja. Completar uma reserva nunca vale a espera. O trigo amadurece 40 segundos depois de uma colheita.

Sempre que parte para um lugar novo, ao decidir o que fazer ou ao chegar e escolher o próximo passo, o humano confere se as necessidades duram o caminho a 2,5 tiles por segundo, contando o que carrega. A necessidade para a qual a caminhada serve não conta: ir atrás dela é a resposta. Se a outra acabaria antes da chegada, ele cuida dela primeiro. Na semente 966467917, o #14 morria de sede aos 24:37 no meio do caminho até um trigo a 112 tiles; agora ele bebe antes.

### Territórios

Cada humano nasce com uma ambição de 0 a 1, sorteada pela semente e elevada ao quadrado, de modo que a maioria tem pouca e alguns têm muita. É um traço, não uma classe social. Quando está tranquilo, um humano pode decidir buscar poder, com chance proporcional à sua ambição. Então coleta pedra e madeira fora de territórios alheios, fabrica uma lança e reivindica um quadrado de 10 × 10 ao redor de uma fonte livre: uma pedra, uma árvore, trigo ou uma margem. Reivindica o recurso com menos governantes, na ordem pedra, madeira, trigo, água em caso de empate, de modo que o primeiro governante tende a ficar com a pedra, o segundo com a madeira, e assim por diante, como na seção 3.

- Só os armados reivindicam, um território cada. Uma reivindicação só acontece se o quadrado inteiro estiver livre: reivindicar sobre a terra de outro governante significaria conflito armado, que ainda não existe. Os quadrados podem se encostar.
- Entre armados, o reconhecimento é automático. Terra já governada só é tomada à força (veja Conflito e troca de dono).
- **Lei da sociedade:** ninguém coleta no território de outro. Atravessar é permitido. Os humanos obedecem; a desobediência vem depois.
- Um território acaba quando seu governante morre, e seus tiles ficam livres. A transferência de um território para outro dono está pronta para a desobediência.
- **Crescimento:** quando está tranquilo, um governante pode decidir crescer, com a mesma chance proporcional à ambição. Ele vai pessoalmente, armado, até uma fonte livre do seu recurso. A terra colada à sua vem primeiro: ele escolhe a fonte mais próxima a partir da qual consegue crescer sem deixar buraco, e anexa o maior retângulo, até 10 × 10 ao redor da fonte, que encoste no seu território e não tome terra de ninguém. Assim ele também consegue fechar faixas estreitas entre territórios. Só sem uma fonte assim ele anexa uma parte separada, e então apenas um quadrado de 10 × 10 inteiro livre. Um território pode acabar em partes separadas; seu estoque continua no primeiro centro. Ele para de crescer quando não resta nenhuma fonte que possa tomar.

Cada território tem uma cor, mostrada como preenchimento semitransparente e contorno; o contorno do governante assume essa cor. O código está em `src/simulation/humanity/territory/`.

Sem escambo, as reivindicações decidiam quem vivia: em alguns mundos, todos os campos de trigo acabavam dentro de territórios de trigo, e todos os outros morriam de fome em poucos minutos, inclusive os governantes da pedra, da madeira e da água. O poder não elimina as necessidades materiais dos governantes (seção 3.4). É o escambo que os mantém vivos.

### Escambo e preços impostos pela força

Um recurso com governante vale 5; um sem governante vale 1. Os preços são os mesmos para todos, então entre governantes seus recursos valem o mesmo, como na seção 3.3. Produtos valem seus insumos: o pão vale trigo mais água, a lança vale pedra mais madeira. O código está em `src/simulation/humanity/economy/`.

- **Estoque:** cada território tem um estoque no centro, marcado por uma bandeira. O governante o mantém abastecido com 20 unidades do seu recurso (sob a instituição, 20 vezes o seu preço, até 200), tira dele o que precisa para comer e beber, e carrega 2 pedras ou madeiras para pagar o que compra. Um governante sem nada para pagar volta para buscar no estoque. Os pagamentos entram no estoque, que não tem limite: a riqueza se acumula.
- **Compra:** um humano que não consegue coletar comida ou água onde pode vai ao estoque mais próximo que tenha e compra até completar a reserva. Paga com os bens que cobrem o preço com o menor excedente e depois com menos unidades; não há troco. Comida nunca é paga com comida, nem água com água, e lanças nunca são oferecidas.
- **Pagar sem moeda:** um humano sem nada para oferecer coleta recursos livres (água, madeira, pedra, trigo, nessa ordem) para pagar. Quando os quatro recursos têm governante, os desarmados não têm mais o que oferecer: é aí que entra o trabalho em troca de proteção (seção 4).

Os mundos que entravam em colapso sem escambo agora sobrevivem. As trocas são raras enquanto restam recursos livres: só compra quem não consegue coletar.

### Trabalho e proteção

Ninguém escolhe trabalhar para outro por preferência. Os governantes querem trabalhadores, que aumentam sua riqueza, e oferecem o sustento: comida e água do seu estoque. Um governante oferece sempre que o estoque tem os dois.

- **Dificuldade:** cada humano acompanha a parte do seu tempo recente (cerca de 2 minutos) que passa pagando para sobreviver: coletando para pagar ou indo comprar comida ou água. Uma compra que falha soma 0,25. O HUD a mostra ao lado da ambição.
- **Aceitar:** um humano desarmado e sem território cuja dificuldade chega a 0,5 vai até o governante mais próximo que oferece o sustento e vira trabalhador.
- **Último recurso:** um humano com uma necessidade urgente e para quem nada mais funciona (não consegue coletar, não consegue comprar e não tem nada livre para coletar e pagar) ainda vai ao estoque mais próximo que tenha o que precisa, e o governante o aceita ali. Manter uma reserva nunca é motivo suficiente.

- **Proteção:** ainda não há violência, então por enquanto proteção significa poder trabalhar dentro do território e ter acesso ao estoque para sobreviver.
- **Trabalho:** quando está tranquilo, o trabalhador coleta o recurso do governante dentro do território e leva tudo para o estoque do governante. Um governante com trabalhadores para de trabalhar.
- **Sustento:** dentro do território, o trabalhador retira do estoque comida e água até a sua reserva, nada mais.
- **Primeira falta:** um trabalhador que aceitou o sustento sabia que o estoque podia faltar. Na primeira vez que precisa pagar a própria comida ou água, sua dificuldade não cresce: pagar conta como não pagar, e uma compra que falha não soma nada. Isso dura até o estoque voltar a sustentá-lo; dali em diante, toda falta conta. Só tem isso quem aceitou a oferta: não quem foi tomado, preso por dívida ou empregada como mãe do herdeiro.
- **Lei da sociedade:** no território do governante, o trabalhador coleta apenas para o estoque, nunca para si.
- **Fim:** se o estoque do governante não consegue alimentar o trabalhador e nada mais funciona, o trabalhador vai embora e procura outro governante. Quando o governante morre, os trabalhadores ficam livres.
- Trabalhadores não buscam poder enquanto estão empregados; só rompem desobedecendo e se armando (veja Desobediência).

Os trabalhadores são desenhados com a cor do território do governante.

Sem recrutamento, o trabalho só aparecia depois que os territórios cresciam sobre todas as fontes livres do que os desarmados precisam. A água é a última a ser tomada: os lagos têm centenas de tiles de margem. Em 30 sementes ao longo de 60 minutos, surgiram trabalhadores em só 3, depois de 32 minutos. Crescer colado à própria terra, sozinho, não mudou isso, e a sobrevivência caiu de 305 para 282 dos 360: com a água cercada mais rápido, humanos morreram de sede ou fome em viagens longas em vez de se juntarem a um governante.

Com recrutamento, nas mesmas 30 sementes, surgiram trabalhadores em 28, 76 humanos no total, o primeiro entre 6 e 57 minutos (mediana de 14). Nenhum deixou seu governante. Sobreviveram 336 dos 360 humanos. A instituição, fundada em 29 sementes entre 191 e 1223 segundos, ainda costuma vir antes do trabalho.

### Instituição econômica

Uma vez por segundo, os governantes verificam três condições juntas: há pelo menos 3 governantes vivos; um governante vivo perdeu pelo menos 40 comprando de outros governantes, então os preços por força recaem sobre os próprios governantes; e nenhum governante, com seus guardas armados, venceria todos os outros juntos com chance acima de 0,5, como numa luta. O prejuízo de cada compra entre governantes, antes da instituição, é o preço por força menos o valor pela escassez naquele momento: o pão, imposto a 10 e valendo de 2 a 6 pela escassez, é prejuízo; a pedra, imposta a 5 e valendo de 20 a 128 à medida que se esgota, é ganho. Então cada governante compara sua parte na riqueza dos governantes, o estoque e o que carrega, pelos preços por força e pelos preços por escassez. Aqueles cuja parte cresce com a escassez são os fundadores; fundam a instituição quando, somados governantes e guardas armados, venceriam aqueles cuja parte diminui, de novo com chance acima de 0,5. Humanos livres e trabalhadores não contam. Ela sobrevive aos fundadores.

Antes, era fundada no momento em que cada um dos quatro recursos brutos tinha um governante, com todos os governantes como fundadores. Depois, por um tempo, bastava uma compra entre governantes: em 8 sementes e 60 minutos, foi fundada em 5 mundos entre 631 e 1404 segundos, uma vez depois de uma compra de pedra que favoreceu o comprador, e duas depois de uma compra sem outra por 30 a 40 minutos. Com o prejuízo acumulado, nas mesmas sementes foi fundada em 3 mundos, entre 1241 e 1969 segundos, por 3 a 5 de 7 a 9 governantes, com o prejuízo vindo da compra de pão sob o monopólio. Em 2 mundos nenhum governante comprou de outro. Em relação à compra única, as trocas foram de 1435 para 1889, os sobreviventes de 193 para 174, os trabalhadores de 68 para 56 e os nascimentos de 124 para 123.

- **Escassez:** o preço de um recurso bruto vem de quantas unidades dele existem no mundo, somando todos os estoques e os inventários de todos os humanos vivos. O recurso mais abundante custa 1; cada outro custa a quantidade do mais abundante dividida pela sua. Um recurso sem unidades conta como 1.
- **Produtos:** o pão e a lança custam a soma dos insumos (trigo + água; pedra + madeira).
- **Imparcial:** o preço deixa de depender de quem é o dono do recurso; o multiplicador da força acaba.
- **Desigual:** trabalhadores não podem mais comprar pedra nem madeira, para não fazerem uma lança e reivindicarem terra. Ainda podem coletá-las para pagar por outros bens.

O HUD mostra se os preços são definidos pela força ou pela escassez, com o momento da fundação.

#### A construção da instituição

Fundar a instituição ainda não muda os preços: ela é construída para regulá-los, e os preços por escassez só valem quando a construção está de pé. Os fundadores dividem o custo, 45 madeiras (as 20 de um estoque vezes 9 tiles sobre 4), pelo quanto a fatia de cada um na riqueza dos governantes cresce dos preços por força para os preços por escassez, e as sobras vão para as maiores frações. A madeira é empilhada no tile livre, fora de qualquer território, mais próximo do meio dos estoques dos fundadores. A parte de cada fundador sai do seu estoque: o primeiro trabalhador dele que não é guarda, ou senão o primeiro guarda, tira a madeira do estoque e leva até a pilha, desde que o estoque tenha comida e água para sustentá-los; senão eles se viram sozinhos e o próprio fundador leva, como faz sem ninguém trabalhando para ele; sem madeira no estoque, primeiro coleta madeira para ele. Os trabalhadores fazem isso depois da madeira para a construção do próprio estoque, um guarda deixa a escolta para isso, e os governantes fazem antes de repor o estoque. Quem herda a terra de um fundador herda a parte dele; a parte de um fundador que deixa de governar é dividida entre os outros que ainda governam, pelo que ganham. Com toda a madeira, a instituição é construída no lugar livre mais próximo da pilha, fora de qualquer território: 3x3 tiles e uma porta abaixo do meio, caminháveis e sem nada em cima. As duas fileiras de baixo bloqueiam a passagem e a de cima pode ser atravessada. Nenhum território pode tomar os seus tiles. Ela nunca desaba. O crédito só passa a ela depois de construída, no primeiro calote a partir daí.

Em 16 sementes e 2 horas, a instituição foi fundada em 11 mundos, entre 1109 e 2896 segundos, e construída em todos, de 202 a 4279 segundos depois da fundação (mediana de 975). Antes de guardas e fundadores poderem levar, um mundo nunca terminou: o estoque de um fundador não tinha comida nem água, então o único trabalhador passava o tempo buscando água e comprando pão e nunca trabalhava. Se nenhum fundador continuasse governando, a parte que falta não iria para ninguém e a instituição nunca seria construída. A construção é desenhada por código até ter um sprite próprio, `assets/sprites/objects/institution.png`; antes dela, a pilha é desenhada como toras. O código está em `src/simulation/humanity/institutions/building.py`.

Em 10 sementes ao longo de 60 minutos, a instituição foi fundada em 9, entre 191 e 487 segundos. Os trabalhadores acumulam trigo no estoque do governante (centenas de unidades, mais de 2000 em uma semente), então o trigo vira o recurso mais barato, enquanto a água, que só o seu governante estoca e só até 20, chega a preços de 42 a 82. Em 8 sementes sobreviveram 10 ou 12 dos 12 humanos; na semente 0, só 3, a maioria trabalhadores do governante do trigo que morreram de sede: o estoque do empregador só tinha trigo, e a pedra que coletavam para pagar não cobria o preço da água.

Por isso, o governante estoca conforme o preço: sob a instituição, a meta é 20 vezes o preço do seu recurso, até 200. Um recurso caro atrai oferta, como um dono que quer vender mais dele. Governantes com trabalhadores não repõem o estoque; seus trabalhadores o enchem.

Um humano paga tudo de uma vez, com o que carrega, e não há troco. Quando um bem custa mais do que alguém consegue carregar do mais barato, ele não pode ser comprado: em uma semente, três governantes da pedra morreram de fome com 9 águas enquanto o trigo custava 9,77. O crédito no estoque agora resolve isso, e a instituição assume o crédito no primeiro calote (veja Crédito).

Em 30 sementes ao longo de 60 minutos, com o estoque seguindo o preço e sem reivindicações sobre a terra de outros: sobreviveram 305 dos 360 humanos (287 antes das duas mudanças), nenhum mundo caiu para 6 sobreviventes ou menos (4 antes), e o maior preço de um recurso bruto foi 16,7 (82 antes). O trabalho ficou raro: trabalhadores aos 60 minutos em 3 mundos (22 antes). Cada mudança o reduz: com estoques mais cheios, comprar fica mais fácil, e sem reivindicações sobrepostas parte da margem fica livre para sempre, então os desarmados sempre podem beber e comprar comida com água.

### Monopólio do pão

- **Plantio:** o trigo é plantado onde falta. Qualquer um planta onde cultiva, quando as plantas de trigo que conhece ali, maduras ou crescendo, são menos de uma para cada um que alimenta: um governante na sua terra, para si, para os filhos que cria e para os trabalhadores; um trabalhador na terra do seu governante, contando os do governante; um livre em chão sem dono a até 20 tiles de casa, para si e para os filhos que cria. Uma planta amadurece em 40 segundos e dá 2 trigos, quase o dobro do que alguém come nesse tempo; uma para cada um deixa margem para a caminhada até ela. Além disso, enquanto a terra de outro tem trigo, um governante sem trigo na sua planta nela o que houver, para deixar de depender dele. Só planta o trigo que pode dispensar: o que carrega além da reserva, ou o que o estoque tem além do estoque-alvo. Sem trigo nenhum e sem trigo livre, esse governante compra sementes (veja Sementes). Não há limite para o campo além do trigo e dos tiles livres: os trabalhadores colhem o trigo para o estoque, além dos outros recursos do território, então uma boa colheita é plantada de novo. Planta primeiro sobre um túmulo, onde o trigo cresce duas vezes mais rápido, e senão no tile livre mais próximo. Só vai a um tile que viu livre, até onde lembra, como lembra dos recursos; um tile ocupado nesse meio-tempo é visto ao chegar, e o próximo é tentado. Em 16 sementes de uma hora cada, as mortes foram de 70 para 41, os conflitos de 34 para 19 e as trocas de 2865 para 735; a instituição foi fundada em 5 mundos em vez de 10.

  Sem o antigo limite de 4 plantas, em 30 sementes ao longo de 60 minutos, o maior campo de cada mundo chegou em média a 64 plantas (8 antes), até 98, quase um território inteiro. O monopólio começou mais cedo (348 segundos em média, 422 antes), o pão custava 2,75 no fim (3,00), as trocas caíram de 5915 para 4143, porque menos humanos precisaram comprar comida, e sobreviveram 318 dos 360 humanos (310).
- **Sementes:** um governante rival sem trigo no território, sem trigo no estoque e sem trigo livre para coletar compra sementes dos livres: vai até o humano livre mais próximo que aceite vender e compra um trigo, pagando com o que carrega ou buscando antes o pagamento no estoque. Os livres vendem o trigo além da reserva de comida por qualquer pagamento justo, e o trigo da reserva só por um alimento que alimente mais que o trigo (hoje, só o pão). A troca acontece a até 2 tiles do vendedor, que pode estar andando. É raro: em 30 sementes ao longo de 60 minutos, foram compradas 7 sementes, em 5 mundos; os rivais costumam ter trigo no estoque vindo de pagamentos.
- **Gatilho:** na primeira vez que um governante de outro recurso planta, o monopólio começa, para sempre.
- **Trocas:** governantes e seus trabalhadores deixam de trocar trigo. Nenhum estoque o vende e eles não pagam com ele; quem tem trigo ainda pode comê-lo ou plantá-lo. Só o pão é vendido. O monopólio é uma decisão dos governantes, não uma lei do mundo: um humano livre, sem território e sem empregador, ainda paga com trigo para sobreviver, inclusive pelo pão: as sementes que ele troca vão parar nos estoques, onde governantes rivais as plantam. Nenhum estoque vende trigo de volta, então pagar comida com comida não vira um ciclo. Isso é raro: o trigo conta para a reserva de comida, então quem o carrega o come antes de comprar. Em 6 sementes ao longo de 60 minutos, humanos livres pagaram com trigo 2 vezes no total.
- **Padeiros:** cada governante e seus trabalhadores transformam o trigo do estoque em pão com a água do estoque (3 s por pão), até a meta de estoque do pão. Sem água no estoque, coletam água para ele.
- **Escassez:** cada pão conta como o trigo e a água que tem. Sem isso, assar fazia o trigo parecer raro: em uma semente o pão chegou a 20,7, mais do que alguém conseguia carregar para pagar, e quatro governantes morreram de fome enquanto o estoque do trigo tinha 36 pães.

O HUD mostra quando o monopólio começou, na linha abaixo dos preços.

Em 30 sementes ao longo de 60 minutos, o monopólio começou em 29, entre 187 e 760 segundos, em geral perto da fundação da instituição. Quase nunca se plantou sobre túmulos: a maioria fica fora dos territórios. Sobreviveram 341 dos 360 humanos (336 antes do monopólio), surgiram trabalhadores em 25 mundos (28 antes), e aos 60 minutos o pão custava 3,6 na mediana, no máximo 6,8.

### Desobediência

As regras da sociedade podem ser quebradas; as leis do mundo, não.

- **Quem:** a cada decisão, um trabalhador pode se tornar desobediente, com chance de 3% vezes a sua ambição mais a sua dificuldade: os ambiciosos querem poder, os que sofrem querem sobreviver. Desobediente, continua assim até ser pego ou se armar.
- **Esconder:** enquanto trabalha, um trabalhador desobediente guarda para si uma unidade de cada pedra ou madeira que coleta para o estoque.
- **Coletar para si:** coleta comida, água, pedra e madeira para si dentro do território do seu governante.
- **Conseguir o que falta:** a pedra ou madeira que o seu governante não produz, ele coleta onde estiver livre; senão troca em segredo com um desobediente de outro governante, que carrega o que escondeu; senão compra em segredo do estoque de outro governante, embora trabalhadores não possam comprar pedra ou madeira; e por último rouba da terra de outro governante. O dono daquela terra, ou os seus guardas, pode ver o roubo a até 5 tiles e tomar de volta o que foi roubado. Ele nunca paga com a pedra ou a madeira que guarda para a lança.
- **Armar-se:** com pedra e madeira, faz uma lança. Armado, não serve a ninguém: deixa o governante e busca poder como qualquer humano ambicioso.
- **Ser pego:** um governante vê uma regra quebrada a até 5 tiles. Ele leva para o estoque a pedra e a madeira que o trabalhador carrega e o expulsa.

O HUD mostra, numa linha própria, as regras quebradas, os trabalhadores pegos, as trocas e compras secretas e os roubos, e marca os trabalhadores desobedientes.

Em 30 sementes ao longo de 60 minutos, 44 dos 97 trabalhadores se tornaram desobedientes, 113 regras foram quebradas e 23 trabalhadores foram pegos. 20 trabalhadores se armaram e deixaram o governante; nas 4 sementes conferidas em que isso aconteceu, todos os 11 reivindicaram um território, porque ainda havia terra livre. Sobreviveram 325 dos 360 humanos (333 antes).

No começo nenhuma troca secreta acontecia. A pedra ou madeira que faltava quase nunca estava livre: as fontes ficavam no território de outros governantes, e a coleta falhou 452 vezes em 460. Trabalhadores de outros governantes também nunca carregavam nenhuma, porque entregam tudo ao estoque na hora; só os governantes carregavam. Os desobedientes ficavam presos e continuavam trabalhando. Com a compra secreta e o roubo, em 30 sementes ao longo de 60 minutos, 21 trabalhadores se tornaram desobedientes e 13 compraram em segredo; 10 foram pegos e 13 se armaram. Trocas entre desobedientes e roubos não aconteceram: algum estoque sempre vendia o que faltava. Sobreviveram 310 dos 360 humanos.

### Conflito e troca de dono

- **Quem luta:** um trabalhador que se arma se volta na hora contra o seu governante, e o mesmo faz um guarda que se torna desobediente. Qualquer humano armado sem território e sem terra livre para reivindicar desafia o governante mais próximo do que mais precisa (trigo quando a fome está mais baixa, água quando a sede está).
- **Força:** individual. Cada humano nasce com uma força entre 0,5 e 1,5; a lança a dobra, e a fome ou a sede a reduzem, até a metade quando chegam a zero.
- **Como:** o desafiante vai até o governante e luta ao alcançá-lo. Corpo a corpo, os lutadores se enfrentam um contra um, aliados primeiro e líderes por último; cada duelo é vencido com a parte de cada um na soma das duas forças, e quem perde morre. A luta acaba quando um lado não tem mais ninguém.
- **Aliados:** qualquer um a até 5 tiles do governante pode tomar um lado: o que lhe dá mais ganho esperado, a chance de vencer e viver vezes o que o vencedor lhe dá, contra a chance de morrer. Um lugar de trabalho vale 1, e morrer custa 1. Trabalhadores mantêm o lugar seja quem for o vencedor e ficam de fora; o guarda de um governante só mantém o seu defendendo.
- **Resultado:** quem perde morre e é enterrado. Um desafiante que vence fica com o território inteiro, com estoque e trabalhadores. Guardas que ficaram de fora são expulsos; aliados sobreviventes servem ao vencedor, como guardas se ele ainda vencer todos eles. O reconhecimento é automático.

### Guardas

- **Quem:** um governante arma o mais fraco dos seus trabalhadores que ele ainda venceria junto com todos os outros guardas, e assim continua o mais forte. A lança é feita com pedra e madeira do estoque, ou coletadas.
- **O que fazem:** escoltam o governante, a até 2 tiles, em vez de trabalhar; vigiam, vendo regras quebradas a até 5 tiles como o governante; e podem lutar por ele, se for do seu interesse.
- **Desobediência:** um guarda pode se tornar desobediente com a mesma chance de um trabalhador. Já armado, ele se volta na hora contra o governante; uma guarda grávida, que lutaria com metade da força, espera o filho nascer, assim como um guarda cujo filho a governante está esperando; a decisão só vale enquanto ainda for guarda daquele governante. Qualquer um que desafiaria uma governante grávida de um filho seu também espera, para preservar a descendência; os outros não esperam.

O HUD conta os conflitos, as trocas de dono e os guardas na linha da sociedade, mostra a força de luta de cada humano e marca os guardas. Um guarda que assa pão não se volta contra o governante: só fazer uma lança faz isso.

Em 30 sementes ao longo de 60 minutos, os governantes armaram 36 guardas em 17 mundos, nunca mais de 2 ao mesmo tempo. Houve 30 conflitos, e 16 deram um novo dono a um território. 16 foram começados por guardas contra o próprio governante, 12 por trabalhadores armados e 2 por armados sem terra. Um guarda defendeu o governante, um se juntou a um desafiante contra ele e 4 ficaram de fora e foram expulsos; 2 humanos livres tomaram um lado. Sobreviveram 310 dos 360 humanos. Esses números já incluem o crédito, a compra secreta e uma correção: um guarda que assava pão se voltava contra o governante como se tivesse acabado de se armar, o que fazia as contagens anteriores de lutas começadas por trabalhadores armados incluírem alguns guardas.

### Crédito

Cada estoque guarda uma conta para cada humano: crédito quando ele pagou mais que o preço, dívida quando pagou menos. As contas são do estoque: passam com ele a um novo governante, e somem com o devedor ou com o território.

- **Pagar:** o crédito no estoque paga primeiro. Pagar mais que o preço deixa a diferença como crédito, o troco que o escambo nunca deu.
- **Dever:** quem não consegue pagar pode comprar fiado se o governante, ou um dos seus guardas, o venceria; um guarda do governante, só se o governante o venceria. Governantes de outros territórios nunca devem. O comprador paga o que tem e deve o resto; uma dívida por vez.
- **Cobrar:** a dívida vence 180 segundos depois. O governante vai até o devedor, se ainda consegue fazê-lo pagar, e leva para o estoque tudo o que ele carrega, lança inclusive. O que ainda faltar, o devedor paga trabalhando para o governante: cada unidade que coleta paga o seu preço, e, quitada a dívida, ele fica livre de novo.

**A instituição financeira.** Continua havendo uma só instituição por mapa: no primeiro calote, uma dívida vencida que o governante não consegue mais cobrar porque o devedor ficou forte demais, a instituição econômica passa a controlar também o crédito. Calotes antes de ela existir só são contados.

- **Uma conta por humano,** válida em todos os estoques: crédito ganho num estoque paga em outro, e uma dívida num estoque impede fiado em qualquer um.
- **Um limite:** ninguém deve a um estoque mais do que um trabalhador pagaria coletando o seu recurso até a dívida vencer: 8 unidades por minuto, como medido, vezes 180 segundos, vezes o preço do recurso.
- O estoque que vendeu fiado continua cobrando, à força, e as dívidas com um território acabam com ele. Não há juros.

O HUD mostra numa linha própria quem controla o crédito, os devedores e os calotes, e as contas de um estoque no seu tile.

Em 30 sementes ao longo de 60 minutos houve 545 vendas fiado em 27 mundos e 172 dívidas cobradas. Quase toda cobrança quitou a dívida inteira: só um devedor precisou pagar trabalhando. As trocas foram de 3153 para 5649, os trabalhadores de 99 para 80 e a sobrevivência de 314 para 316 dos 360; o crédito virou um jeito de sobreviver além de trabalhar para um governante.

Com a instituição financeira, nas mesmas 30 sementes houve 9 calotes, e a instituição assumiu o crédito em 6 mundos, entre 845 e 2853 segundos; um mundo sem instituição teve 3 calotes. O limite nunca recusou uma venda: as dívidas ficam pequenas, no máximo cerca de 6. 546 vendas fiado, 165 cobranças, 5566 trocas e 316 sobreviventes: quase nada mais mudou.

### Nascimentos e herdeiros

Metade dos humanos é fêmea, metade macho. Uma fêmea bem alimentada (saciedade e hidratação de pelo menos 70) a até 2 tiles de um macho bem alimentado pode engravidar, com chance de 2% por segundo enquanto ficam perto; grávida, ela sente fome e sede 1,5 vez mais rápido. Quando há mais de um macho bem alimentado perto, uma fêmea com ambição abaixo de 0,5 acasala com o primeiro deles, na ordem em que os humanos vieram ao mundo; a partir de 0,5, o pai é sorteado entre eles com chance proporcional a força vezes ambição, e sem ambição entre eles, qualquer um. Ninguém procura parceiro: só contam os que já estão perto. Em 8 sementes e 60 minutos, só 19 de 134 concepções tiveram mais de um macho perto, e em 16 delas o pai foi o mais forte e ambicioso. O filho nasce 120 segundos depois, onde a mãe está, e ela não pode engravidar de novo por 300 segundos. A força e a ambição do filho são a média dos pais com algum acaso.

Parentes próximos são pais, filhos e irmãos, meios-irmãos incluídos. Entre eles, e entre uma criança e quem a criou, a chance de concepção não é sorteada até 100 segundos depois de o mais novo crescer; até lá, um macho assim por perto não conta entre os possíveis pais. Ninguém se afasta de ninguém: eles andam e ficam juntos como antes. Quem criou uma criança sem ser pai ou mãe dela só tem essa espera. Depois disso, um filho de parentes tem 25% de chance de nascer reduzido, com força e ambição pela metade, e a história conta isso. Por isso parentes podem se recusar quando uma concepção acontece: um governante, macho ou fêmea, sem herdeiro vivo sempre recusa; um com herdeiro recusa 25% das vezes, a chance de um filho reduzido; qualquer outro recusa metade disso, 12,5%. Recusada, a chance passa, e pode vir de novo.

A dificuldade também pesa na concepção. Quando uma acontece, cada um do par recusa com chance igual à própria dificuldade, a parte do seu tempo recente gasta pagando para sobreviver; para quem não tem dificuldade nada é sorteado, então quem não passa aperto concebe como antes. Poucos recusam: quem paga para sobreviver raramente está alimentado o bastante para conceber. Em 16 sementes e 60 minutos, os sobreviventes foram de 322 para 336 e os nascimentos de 247 para 243.

O primeiro amante de um governante é o outro pai ou mãe do filho mais velho, e um filho a caminho conta depois dos nascidos; quando esse amante morre, o lugar passa na hora para o outro pai ou mãe do filho seguinte, na ordem em que nasceram, e só fica vago enquanto nenhum deles estiver vivo. Enquanto esse amante vive, o governante só se envolve com outra pessoa se venceria o amante armado, com os próprios guardas ao lado, com chance acima de 50%; uma governante se conta grávida, com metade da força, porque o amante poderia se voltar contra ela enquanto ela espera o filho do outro. Com o próprio primeiro amante não há o que pesar. Em 16 sementes e uma hora, governantes recusaram 12 vezes, 10 delas governantes mulheres; os nascimentos foram de 120 para 106, os sobreviventes de 232 para 224 e as mortes de 80 para 74, quase tudo de histórias que se separaram depois de uma só recusa: na semente 8, uma recusa aos 8,9 minutos, e 16 nascimentos viraram 9.

- **Infância:** por 300 segundos a criança segue quem a cria, a mãe, e come e bebe do que ela carrega, a até 2 casas dela. Não trabalha, não troca, não compra fiado e não luta. Se a mãe morre, coleta sozinha o que precisa. Crescida, assume a posição dela: trabalhadora do governante dela, ou livre.
- **Gravidez:** uma fêmea grávida ou uma criança luta com metade da força, não toma lado e não busca terra. Por isso os filhos machos são preferidos como herdeiros.
- **O herdeiro:** o filho macho vivo mais velho do governante ou, sem filho macho, a filha viva mais velha, que perde o lugar quando nasce um macho. O governante emprega a mãe do herdeiro: ganha uma trabalhadora e quem cuide da criança. Se ela trabalha para outro governante, ele obtém o trabalho dela à força se ele e seus guardas venceriam aquele governante e os guardas dele; senão, paga o valor do trabalho dela do próprio estoque: o que uma trabalhadora coleta em 180 segundos, cerca de 24 unidades do recurso do governante dela ao preço atual. Sem como pagar, ela fica. O herdeiro adulto que trabalha para outro governante é trazido do mesmo jeito.
- **Aliança:** dois governantes cujos herdeiros são da mesma linhagem são aliados enquanto os dois herdeiros vivem: o mesmo herdeiro, filho dos dois, ou um herdeiro pai ou mãe do outro. Quem quer que herde, a linhagem terá as duas terras, então a queda de um é perda do outro. Sem o segundo caso, a herdeira adulta de uma governante que também era mãe do herdeiro de outro governante era trocada de um para o outro pelos dois a cada passo: 942 trocas em 15 minutos numa semente; em 8 sementes e 60 minutos, agora são 5. Nenhum tira o herdeiro do outro; ele fica onde está. Governantes nunca desafiam uns aos outros, então aliados também não. Numa luta perto de um deles, o outro toma o seu lado, contando a terra como valendo 3 lugares, como o herdeiro. Os estoques vendem um ao outro fiado, e essas dívidas não são cobradas à força nem contam como calote. O herdeiro herda cada terra quando o pai ou a mãe morre, adulto e armado, e com as duas as unifica: um território com os dois recursos, com as partes separadas se não se tocam, e um estoque, no centro da primeira, com o que os dois tinham e as contas. Os trabalhadores coletam o recurso de que o estoque tem menos, pelo estoque-alvo.

Um território não se limita a um recurso: qualquer fonte dentro dele, uma pedra, uma árvore, trigo ou um tile à margem da água, é do governante, coletada por ele e pelos trabalhadores e vendida no estoque. O governante é dono de tudo isso, mas só dentro da sua terra: todo recurso com fonte ali conta como governado, para os preços por força, para o monopólio do pão e para quem planta por falta de trigo; a terra continua crescendo sobre mais do que motivou a tomada. Até 2026-12-28, só o que foi reivindicado, ou herdado, fazia um recurso ter governante. Em 8 sementes e 60 minutos, os territórios produziram 2,2 recursos em média; as trocas foram de 1248 para 1584, os sobreviventes de 160 para 151, os trabalhadores de 70 para 61 e os nascimentos de 145 para 115. Num mundo não houve troca nenhuma: os 9 governantes tinham o que precisavam dentro da própria terra.

Flores nascem em grupos pela grama. A flor arrancada some, e a cada 60 segundos cada flor tem chance de 0,1 de semear outra num tile de grama livre ao lado; sem nenhuma, elas não voltam. Nada limita o total além da colheita. Duas flores viram um adubo em 3 segundos. O trigo plantado com adubo cresce 1,5 vez mais rápido até a colheita, menos que sobre um túmulo (2 vezes), e o adubo aparece no chão, sob o trigo. Flores só valem a coleta num território que planta trigo: o governante e os trabalhadores as levam ao estoque, e o governante aduba ao plantar. Um humano livre coleta o que rende mais por segundo de trabalho pelos preços do momento, adubo incluído; então só faz adubo para vender quando o adubo compensa. Em 7 sementes e 3 horas, as flores cresceram cerca de 100 a cada 30 minutos, chegando a 380 a 712 onde pouca gente as colhia; em 3 mundos populosos, a colheita as reduziu para 37, 4 e nenhuma. Foram feitos 115 adubos, 104 por governantes, 8 por trabalhadores e 3 por humanos livres.
- **Herança:** quando o governante morre, o território passa ao herdeiro só se ele for adulto e armado; senão, acaba. Os trabalhadores do governante passam com ele.

Nada disso é vínculo: o governante quer um herdeiro porque ele é o único aliado cujo interesse é a terra do governante.

O HUD conta os nascimentos, mostra o sexo, a mãe e o herdeiro de cada humano, e desenha as crianças menores.

Em 4 sementes e 60 minutos houve entre 88 e 174 nascimentos por mundo, e a população foi de 12 para entre 16 e 111. Em execuções mais longas cresce ainda mais rápido, até 328 em 3 horas e 45 minutos num mundo, com a maioria das mortes por sede e fome, inclusive de crianças. Nenhum herdeiro herdou ainda: dos governantes que morreram, a maioria tinha um herdeiro adulto ainda desarmado.

Com a concepção como chance e a gravidez custando comida, em 6 sementes e 3 horas os mundos se dividiram em dois. Em três a população caiu para entre 3 e 7, por lutas e fome, como já caía antes dos nascimentos. Em um ficou em cerca de 22. Em dois a agricultura decolou: o trigo foi de 53 pés para 523 em 2 horas e 30 minutos, com 170 pães nos estoques, e a população acompanhou, até 178 e 310 em 3 horas. Por enquanto os dois casos ficam: uma sociedade pode fracassar, e com comida de sobra cresce até faltar terra ou água.

O mundo é desenhado no tamanho nativo dos sprites e ampliado por um zoom inteiro, sem interpolação.

A simulação avança em passos fixos de 0,1 segundo, qualquer que seja a velocidade dos quadros: uma semente conta a mesma história em qualquer máquina e a qualquer taxa de quadros. Tudo o que acontece é registrado como um evento, com o momento, o tipo e os ids de quem e do que participou: trocas, vendas fiado, cobranças, calotes, regras quebradas, roubos, reivindicações, lutas, trocas de dono, guardas armados, gravidezes, nascimentos, mortes, heranças e a fundação das instituições e do monopólio do pão. As contagens do HUD, as medições e os testes leem os eventos, e a história do mundo pode ser contada a partir deles. O código está em `src/simulation/world/events.py`.

A história é contada a partir dos eventos em frases curtas, cada uma com o horário, numa coluna à direita que a tecla H abre e fecha; com ela aberta, a roda do mouse a rola. Toda mudança na ordem da sociedade é contada: reivindicações, desafios, trocas de dono, heranças e uniões de terras, trabalhadores comprados ou tomados, o monopólio do pão, as instituições, os calotes, as mortes de governantes, os estoques construídos e toda gravidez e todo nascimento, com os dois pais. Eventos comuns só são contados na primeira vez: a primeira troca, venda fiado, cobrança, trabalhador, devedor posto a trabalhar, regra quebrada, trabalhador flagrado, troca escondida, roubo, guarda armado, compra de armas e morte. Os humanos são nomeados por papel e número, como "ruler #2", sem nomes próprios; um território agora produz vários recursos, então os governantes não são nomeados por eles; cada número leva a cor do território a que o humano pertencia quando a linha foi contada, como governante ou trabalhador, e o de um humano livre fica branco. Em 8 sementes e 60 minutos, a história teve de 18 a 39 linhas, contra 34 a 767 eventos. O código está em `src/simulation/world/history.py` e `src/interface/history_panel.py`.

No topo da tela ficam só a semente, os humanos vivos e os territórios, e o tempo decorrido no canto superior direito, com Paused ao lado enquanto o mundo está pausado. Tudo o mais que as seções anteriores dizem que o HUD mostra está no painel de informações, uma coluna à esquerda que a tecla I abre e fecha, em seções: World (zoom, chuva, trabalhadores, trocas, nascimentos), Prices, Society, Disobedience e Credit. O que está sob o mouse, um recurso, um território com estoque e contas, ou um humano, é descrito numa caixa ao lado do cursor, mostrada só quando há algo além de chão vazio, em blocos com título: o tile, o recurso, o território (o que produz, estoque, contas) e cada humano (família, posição, atividade, necessidades, o que carrega, força, ambição e dificuldade), um dado por linha, com os números dos humanos na cor do território. O código está em `src/interface/hud.py` e `src/interface/info_panel.py`. Um clique com o botão esquerdo num humano vivo o põe em foco, com contorno branco no lugar da cor do território; só clicar nele de novo, ou em outro humano, tira o foco dele. Um humano fica em foco por vez, e a câmera não o segue. Atrás de uma árvore, de um trigal ou de uma construção, o contorno dele ainda é desenhado por cima, branco, sem a lança.

### Construções

Um estoque começa como a bandeira no centro do território. O governante e os trabalhadores levam madeira para a construção, coletada onde podem coletar para o governante e levada até a bandeira, como tudo o que é coletado para um estoque é levado até a porta dele; o governante também deixa ali a madeira que carrega além das 2 com que paga. Os trabalhadores levam madeira antes de qualquer outra coisa, e o governante depois de repor o estoque. Com 20 madeiras o estoque é construído no lugar livre mais próximo do centro, dentro do território: 2x2 tiles e uma porta abaixo deles, todos caminháveis e sem nada em cima, sem túmulo e sem outra construção. Os dois tiles de baixo bloqueiam a passagem e os dois de cima podem ser atravessados; o estoque é usado pela porta, o tile abaixo da sua metade esquerda, e a bandeira fica no telhado. Nada é plantado nem cresce nos seus tiles. Enquanto não é construído, o estoque guarda só 20 unidades do que é coletado para ele: o governante e os trabalhadores param de coletar para ele quando está cheio, mas pagamentos, cobranças e bens recuperados de ladrões ainda entram. Construído, não tem limite. Passa com o território a um novo governante e desaba quando o território acaba; a construção de uma terra unida por herança também desaba, e o estoque vai para o da primeira.

Um estoque guarda qualquer coisa. Além do próprio recurso, um governante em casa deixa nele tudo o mais que carrega além da reserva e das 2 unidades de cada bem com que paga, ficando só com a lança, o adubo e, enquanto outro governa o trigo, o trigo que planta; os trabalhadores ficam com o que carregam. Um governante em casa que não consegue pagar com o que carrega tira o pagamento do estoque ali mesmo, somando o que carrega e o que o estoque guarda, e o que tira fica separado: não volta como sobra até ele decidir algo que não seja comprar. Com trabalhadores para sustentar e sem comida, ou sem água, no estoque, o governante e os trabalhadores coletam o que falta para ele onde podem coletar para o governante, antes do próprio recurso. Em 16 sementes e uma hora cada: 256 vivos ao fim em vez de 246, 134 nascimentos em vez de 129 e 70 mortes em vez de 75; 2865 trocas em vez de 1724 e 10638 bens nos estoques em vez de 8415; a instituição fundada em 10 mundos em vez de 3 e construída em 4 em vez de 2. No lago, 10 humanos estão vivos às duas horas em vez de 9.

O que um humano carregava ao morrer, suas coisas e as que levava para um estoque, fica no seu túmulo e pode ser retirado, em 1 segundo, por quem souber dele: um túmulo é visto como qualquer tile, e um fora de vista é lembrado com o que guardava quando visto pela última vez. Valem as regras da terra, como para coletar ali: em terra livre qualquer um retira, dentro de um território o governante e os trabalhadores dele, e os outros só furtando. Um humano em necessidade retira comida ou água de um túmulo que alcança a tempo, a melhor comida primeiro, antes de coletar; um governante ou trabalhador que coleta para um estoque retira dos túmulos da sua terra o que o estoque precisa, antes de coletar, e leva até a porta. O trigo que gasta um túmulo gasta também o que restava nele. Em 16 sementes e uma hora cada, 100 retiradas e 195 unidades; 246 vivos ao fim em vez de 224, 129 nascimentos em vez de 106 e 75 mortes em vez de 74. No lago, 9 humanos estão vivos às duas horas em vez de 11.

O que um governante ou um trabalhador coleta para um estoque é levado até a porta dele, a bandeira antes da construção e a porta depois, separado das próprias coisas, mas nas mesmas 10 unidades das mãos: enquanto o carregam, as próprias coisas têm esse tanto a menos de espaço, e eles não o comem nem o vendem. Eles o levam quando as mãos enchem, quando já têm o que falta para a construção ou o que um estoque não construído ainda guarda, ou quando não há mais o que coletar; de mãos cheias, ele vai primeiro, antes de qualquer necessidade. O trabalho de um devedor paga a dívida quando é entregue. O que é carregado se perde se o território acabar, ou com a morte de quem o carrega.

Em 16 sementes e uma hora cada, contra a coleta que chegava ao estoque na hora: 89 estoques construídos em vez de 95, o primeiro depois de 551 segundos em vez de 416 (mediana), 8572 bens nos estoques ao fim em vez de 23352, 1684 trocas em vez de 1918, 31 conflitos em vez de 44 e 12 terras tomadas em vez de 23; a instituição foi fundada em 5 mundos em vez de 4 e construída em 4 em vez de 3. Nascimentos, mortes e vivos ficaram perto (120, 80 e 232 contra 125, 83 e 234).

Em 8 sementes e 60 minutos, todos os territórios menos 4 foram construídos, o primeiro entre 205 e 409 segundos. As trocas caíram de 1810 para 818, os sobreviventes de 174 para 153, os trabalhadores de 55 para 38 e os nascimentos de 114 para 85; a instituição foi fundada em 3 mundos, como antes. Sem o limite, foram 856 trocas, 176 sobreviventes e 59 trabalhadores; sem os tiles bloqueados, 779 trocas. O limite custa sobreviventes e trabalhadores; o que custa as trocas ainda não se sabe, provavelmente o tempo gasto levando madeira. Numa semente, os humanos livres viveram a hora inteira de trigo e água livres e do próprio pão, e nunca compraram nada. A construção é desenhada por código até ter um sprite próprio, `assets/sprites/objects/store.png`. O código está em `src/simulation/humanity/territory/buildings.py`.

O jogo abre num menu principal, branco com texto preto como o observador, com Continue, New game, Create a custom map, Settings e Quit, escolhidos com o mouse ou com as setas e Enter; Esc volta. Continue lista as partidas salvas, a mais recente primeiro, cada uma com seu mapa ou semente, o tempo do seu mundo e quando foi salva. New game tem duas partes: uma semente, digitada ou deixada vazia para uma aleatória, e os mapas, os que vêm com o jogo e os do próprio jogador. Create a custom map abre o editor num mapa de grama, no mapa de uma semente digitada ou num mapa. Numa partida, Esc abre o menu de pausa, com o mundo parado atrás dele: Resume, Decoration mode, Save game, Settings, Main menu e Quit. Settings, em qualquer dos dois menus, tem a tela (uma janela ou tela cheia no tamanho do próprio monitor), o tamanho da janela (960 × 640, 1280 × 720, 1600 × 900 ou 1920 × 1080), o volume, o volume dos efeitos, a música ligada ou desligada e o seu volume, os volumes de 0 a 100% de 10% em 10%, e o idioma (English, Português ou Español), mudados com as setas para a esquerda e para a direita ou com um clique e guardados na hora em `settings.json`, na pasta do jogador. O idioma muda todos os textos na hora, incluindo a história já contada: uma linha da história guarda o que ela diz, não as suas palavras, e é escrita no idioma em que é mostrada. Os textos são escritos em inglês no código; `src/locales/pt.json` e `src/locales/es.json` traduzem cada um, e um teste confere que todo texto que o código mostra tem tradução nos dois, com as mesmas lacunas. Um texto sobre uma mulher pode ter uma forma feminina, guardada sob o texto em inglês seguido de `|female`: "a governante #1", "trabalhadora", "morta", "la gobernante". "Humano" fica, como nome da espécie. Uma lacuna que põe um artigo ao lado de uma preposição é juntada como o idioma junta ("de o governante" vira "do governante", "a el gobernante" vira "al gobernante"). Os textos em português e em espanhol foram escritos com IA e ainda precisam de uma leitura de quem fala os idiomas. Uma partida salva guarda a versão do estado do jogo de que foi escrita; uma de outra versão é listada como tal e não abre. Para que uma versão nunca seja esquecida, `scripts/save_shape.py` registra, para cada versão, a forma do que uma partida salva guarda, os atributos de cada classe e os membros de cada enumeração alcançados a partir de um mundo e da sua história, e um teste falha enquanto a forma e o registro da versão atual diferirem.

Todo som é feito em código, como nos jogos antigos, com ondas quadradas, triangulares e senoidais e ruído, a 22050 amostras por segundo. Os menus bipam quando a seleção se move, quando algo é escolhido e quando o Esc volta. Num mundo, um marco é ouvido quando o humano de quem ele trata está na tela: um nascimento (pela mãe), uma morte, uma posse de terra, um conflito (pelo desafiante), uma troca de dono (pelo novo) e uma construção (pelo governante); e também um humano na tela começando a coletar trigo, madeira, pedra, água ou uma flor, no máximo um a cada 0,15 s. O vento sopra num mundo e a chuva é ouvida enquanto chove; os dois param enquanto o mundo está pausado, com Espaço ou com o menu de pausa, e a música continua. Os menus e o editor tocam uma faixa fixa, quatro acordes de dó, lá menor, fá e sol a 72 batidas por minuto; um mundo toca uma música calma e lenta composta a partir da sua semente, frase após frase, numa escala pentatônica maior ou menor, com uma tônica e um andamento de 54 a 68 batidas por minuto escolhidos pela semente, com sorteios próprios que nunca tocam os do mundo. A música continua atrás do menu de pausa. Sem um dispositivo de som, o jogo roda em silêncio. O código está em `src/audio/`. Uma partida salva guarda o estado inteiro do mundo e o seu histórico, então continua exatamente de onde parou e conta a mesma história. Partidas salvas e mapas customizados ficam na pasta do próprio jogador (`%APPDATA%\humanity-simulator` no Windows, `~/Library/Application Support/humanity-simulator` no macOS, `~/.local/share/humanity-simulator` no Linux), no máximo 10 de cada: com 10 guardados, um novo espera o jogador salvar por cima de um ou apagar um. Delete, apertado duas vezes, apaga uma partida salva ou um mapa customizado; Enter, apertado duas vezes, salva por cima de uma partida. Uma partida salva é gravada com pickle, que roda código ao ser aberto, então não se deve abrir uma partida salva por outra pessoa; uma partida de outra versão do jogo aparece na lista mas não abre. O código está em `src/storage.py` e `src/interface/menu.py`.

Um mapa é um cenário: um arquivo JSON, em `scenarios/` para os que vêm com o jogo e na pasta do jogador para os feitos no editor. Ele guarda o mapa inteiro, o terreno de cada tile, cada recurso e cada humano com sexo, ambição, força, fome e sede, e a semente de onde vêm os sorteios enquanto ele roda, então um cenário conta a mesma história toda vez. Um cenário muda o mapa, nunca as regras. O topo da tela mostra a semente e o nome do cenário.

Um mapa de grama recebe uma semente aleatória para os sorteios. As teclas numéricas escolhem a ferramenta: 1 grama, 2 terra, 3 água, 4 árvore, 5 pedra, 6 trigo verde, 7 trigo maduro, 8 flor, 9 humano, 0 borracha. O clique esquerdo pinta ou coloca, arrastando; o direito apaga, primeiro os humanos de um tile e depois o recurso; B alarga o pincel de 1 tile para 3 e 5. A água tira o que está em cima dela, e nada é colocado na água. Árvores, pedras e flores são colocadas crescidas. Um clique com a ferramenta de humano num tile vazio coloca um humano, com os atributos sorteados como quando uma semente coloca humanos; num humano, ele o seleciona, e então X troca o sexo, J e K baixam e sobem a ambição e N e M a força, de 0,05 em 0,05, T lhe dá um nome de exibição e Delete o tira. Os humanos são numerados na ordem em que foram colocados. Um nome de exibição, de letras, algarismos, # e -, até 12, único no mapa, aparece no lugar do número na história, ao lado do mouse e no editor; sem ele, aparece o número. Tirar um humano renumera só os que aparecem pelo número, pulando os números que nomes de exibição como #12 já mostram, e quem nasce depois recebe o próximo número acima de todos eles. Ctrl+S salva o mapa com um nome que tenha uma letra, e ele aparece em New game; um mapa que vem com o jogo é salvo como um do próprio jogador; Enter o joga como seria salvo, e Esc volta ao menu principal. Um mapa começado de uma semente guarda a semente e quantos humanos ela colocou, e os sorteios continuam de onde o mundo da própria semente os deixou: salvo sem mudanças, ele conta a história da semente. O jogo vem com um mapa, `lake`: o trecho da semente 966467917 onde #1, #2, #3, #5, #11 e #12 viviam na versão 1.1.1, aos 7:30: as 32 × 32 casas a partir de (0, 28), a clareira de trigo e pedras e o lago abaixo dela, postas no meio de um mapa de grama de 80 × 60. Os seis aparecem pelos números de então, como nomes de exibição, e mantêm os atributos, necessidades e bens daquele momento, a #12 crescida e filha de #3 e #2, e a #1 está armada e governa a sua terra de 10 × 10 casas no mesmo lugar; o primeiro a nascer ali é o #13. O armazém começa sem construir e vazio, e a história que ele conta a partir daí segue as regras de agora. Um mapa pode guardar, além dos atributos de cada humano, o seu número, o seu nome de exibição, os seus pais e os seus bens, e os territórios com que começa; os pais e a terra acompanham os seus humanos quando o editor os renumera. O código está em `src/simulation/world/scenario.py` e `src/interface/editor.py`.

| Controle | Ação |
| --- | --- |
| WASD ou setas | Mover o observador (Shift acelera). |
| Roda do mouse, `+` e `-` | Zoom. |
| Espaço | Pausar a simulação; o observador continua se movendo. |
| R | Ligar ou desligar a chuva (apenas visual). A chuva também vem sozinha: depois de 10 a 20 minutos do tempo do mundo sem ela, sorteados, chove por 2 a 5, sorteados também, a partir da semente do mundo e à parte dos sorteios da história, então uma semente chove nas mesmas horas. Ligada com R, ela cai pelo tempo de uma chuva sorteada; desligada, espera a chuva que está caindo acabar, e a próxima vem quando sorteada. Um jogo salvo guarda as horas das suas chuvas, não um R apertado. |
| Tab | Modo decoração, também no menu de pausa: o mundo inteiro ocupa a tela, sem os painéis, o relógio, o observador e o mouse, ampliado pelo maior fator inteiro que cabe, ou por uma fração abaixo de 1 quando o mundo é maior que a tela; sem ninguém vivo por 5 segundos, outro mundo começa de uma semente aleatória. Tab ou Esc sai dele; Espaço continua pausando. |
| Esc | Abrir o menu de pausa. |

> O milagre natalino não consiste em transformar o mundo num paraíso, mas em transformar seus habitantes em pessoas capazes de viver nele sem torná-lo um inferno.

No dia 25 de dezembro, pela data do computador do jogador, cai neve em vez de chuva, nas mesmas horas e com o mesmo escurecimento, em silêncio, e o mundo adota a mentalidade do Natal pelo dia. Como os humanos pesam suas escolhas fica em `src/simulation/mindsets/`: antes de pesar uma escolha, o código faz uma pergunta pelo nome, e a resposta vem da primeira mentalidade que tiver uma, nesta ordem: a do próprio humano, se tiver; a do dia, a do mundo; e a padrão, em `default.py`, que responde a todas. Uma mentalidade responde só ao que muda, então `christmas.py` guarda só as diferenças do dia: ninguém se volta contra seu governante, quebra suas regras ou sequer cogita isso; ninguém usa a força, então não há desafios por terra, trabalhadores tomados à força (são pagos) nem dívidas cobradas à força; todo humano anda no passo das crianças que cria, esperando até 10 segundos de cada vez por uma a mais de 2 casas, conta com elas na checagem de viagem e as deixa comer e beber primeiro, e volta com o que falta a uma criança a mais de 2 casas que esteja com fome ou sede, em 50 ou menos; os trabalhadores, como os governantes, deixam as sobras no estoque a que servem; qualquer um que veja qualquer outro sem comida ou água que carrega além da reserva vai lhe dar uma unidade, uma vez por necessidade, com chance de 1 menos sua ambição; cada um fica com um só amante, o outro genitor do filho mais velho vivo, e não tem filho com mais ninguém enquanto esse viver; não há filho entre parentes próximos: um descendente do outro em qualquer grau, irmãos ou meios-irmãos, tio ou tia e sobrinho ou sobrinha, ou quem criou uma criança e essa criança; não há monopólio do pão: os governantes não o começam, e um já começado fica suspenso pelo dia, então os armazéns voltam a vender trigo e ninguém assa para eles, até que volte a valer no dia seguinte; e os túmulos ficam em paz enquanto houver outro caminho: o trigo é plantado fora deles, num túmulo só quando quem planta não conhece outra casa da sua terra para plantar, e sem adubo, e o que guardam só é retirado quando nada mais que o humano conhece supre a necessidade. Uma escolha descartada não é sorteada e recusada: nunca é pesada, então um casal só é sorteado para a concepção se as mentalidades dos dois permitirem, e um governante não pesa a força para tomar um trabalhador. Um mundo rodando à meia-noite troca de mentalidade quando a data muda. A neve cai como `assets/sprites/effects/snow.png` a mostra. `HUMANITY_SIMULATOR_CHRISTMAS=1` faz de qualquer dia Natal, para experimentar.

Em 16 sementes e uma hora cada, o Natal contra um dia qualquer: 259 vivos ao fim em vez de 256, 88 nascimentos em vez de 134 e 21 mortes em vez de 70; nenhum conflito e nenhuma terra tomada, contra 34 e 17; 2904 trocas em vez de 2865 e 17261 bens nos estoques em vez de 10638; a instituição fundada em 9 mundos em vez de 10 e construída em 2 em vez de 4; nada retirado de túmulos, contra 91 retiradas. Nas sementes 1 a 4, de 4 a 11 doações por mundo; quando só parentes davam, 0 ou 1. No lago ninguém morre em duas horas: #13 nasce de #12 e #11 à 1:08, e #14 de #3 e #2 à 1:32. Antes de os estoques guardarem a comida e a água dos trabalhadores, a fome matava três na segunda hora: todo o trigo maduro fica na terra de #1, e o estoque de #3 guardava só madeira.

Quando um humano adulto decide, ele pesa estas opções em ordem, e a primeira em que se põe a caminho é o que faz; elas estão listadas, cada uma com seu nome, como `DECISIONS` em `src/simulation/agents/human.py`, então uma regra nova entra num lugar visível: aceitar uma oferta de trabalho; com as mãos cheias e bens de um estoque entre elas, levá-los ao estoque; atender a uma necessidade urgente; manter a reserva de comida e água; no Natal, voltar a uma criança com fome ou sede; dar a alguém em necessidade; desafiar seu governante; virar guarda; escoltar seu governante; cobrar uma dívida; armar um guarda; assar pão para seu estoque; levar uma carga ao estoque quando ela basta; trabalhar para seu governante; erguer a instituição; coletar a comida ou a água que falta ao estoque; reabastecer seu estoque; construir seu estoque; levar o que tiver para o estoque; plantar trigo; fazer pão; buscar sua ambição. Sem nenhuma, vaga. Uma criança só segue quem a cria.

Para ver o que uma mudança faz, `scripts/measure.py` mede a simulação sem alterá-la: `worlds` roda as sementes 1 a 16 por uma hora cada, 4 de cada vez, e mostra os totais e como cada um se espalha entre as sementes, seu menor, seu valor do meio e seu maior e em quantas sementes foi zero, e as mortes por causa, crianças à parte dos adultos, lidas do morto: de sede ou de fome quando acabou, senão num conflito (`--seeds` para mais sementes, `--christmas` no Natal, `--save` para guardá-los); `story` mostra as duas horas do lago como o painel de história as conta; `fingerprint` resume em um hash os primeiros 30 minutos da história da semente 966467917, igual enquanto nenhuma história mudar; `activities` mostra como os humanos adultos passaram a hora, cada objetivo como parte do seu tempo, o caminho até ele à parte de fazê-lo; `compare` põe medições guardadas lado a lado. `reference` grava tudo isso em `scripts/reference/`, e `check` mede de novo e mostra o que difere dela, as partes do tempo incluídas: uma mudança que não deve mexer nas histórias só deve mostrar "unchanged", e uma que as muda grava uma nova referência no mesmo commit.

## 10. Escopo do primeiro protótipo

- [x] Renderizar o mapa e os sprites existentes.
- [x] Implementar a câmera e/ou movimentação do player observador.
- [x] Distribuir os recursos no mapa.
- [x] Criar humanos autônomos com movimentação, fome e sede.
- [x] Implementar coleta, inventários e crescimento dos recursos.
- [x] Implementar fabricação de lanças e produção de pão.
- [x] Implementar reivindicação e transferência de territórios.
- [x] Implementar escambo e preços inicialmente determinados pela força.
- [x] Implementar trabalho em troca de proteção.
- [x] Implementar a instituição econômica quando houver quatro governantes.
- [x] Permitir ações que contrariem as regras sociais e mudanças de propriedade.

## 11. Decisões ainda abertas

- Distribuição e possibilidade de reposição dos recursos; a pedra finita, a renovação da água pelo clima e a durabilidade das armas são sugestões ainda não confirmadas.
- Influência da chuva sobre a economia e a agricultura.
- Negociação, e reconhecimento de territórios além do automático.
- Comportamento dos humanos, remuneração dos trabalhadores e condições para a adesão a governantes.
- Nome do jogo e detalhes finais da interface.
- Sistemas políticos e outras instituições, reservados para etapas posteriores.

## Princípio central

A civilização não é o ponto de partida da simulação. É o resultado das relações entre indivíduos, recursos, necessidades, poder e regras sociais que se desenvolvem dentro do mundo.

Confiança e lealdade não são sentimentos na simulação: são cálculos de poder e interesse. Uma dívida é honrada onde o credor consegue cobrá-la; um trabalhador obedece enquanto obedecer compensa mais que se rebelar.

Os humanos da simulação têm necessidades, ambição, força e nada além disso. Com isso chegam a trocas, regras, obediência e instituições: uma sociedade que funciona. O que ela não tem, cabe ao jogador notar.

Por isso o jogador não interfere. É a única consciência no mapa, e seu papel é observar.

## Registro de decisões

| Data | Decisão |
| --- | --- |
| 2026-12-20 | Python com pygame-ce, como os outros projetos. |
| 2026-12-20 | Mundo de 80 × 60 tiles gerado por semente, com recursos em aglomerados. |
| 2026-12-20 | Árvores com 6 estágios de crescimento e trigo com 3, de acordo com os sprites. |
| 2026-12-20 | Chuva apenas visual até que sua influência sobre a economia seja decidida. |
| 2026-12-21 | Humanos desenhados como retângulos até que `human.png` exista. |
| 2026-12-21 | Saciedade e hidratação vão de 100 (saciado) a 0 (morte). |
| 2026-12-21 | O trigo cru continua comestível, como na vida real. |
| 2026-12-21 | O pão restaura 50 de saciedade e o trigo cru, 30, porque o grão cru é pouco digerível. O pão consome 1 trigo e 1 água. |
| 2026-12-21 | A lança consome 1 pedra e 1 madeira. |
| 2026-12-21 | A ambição, um traço de 0 a 1, decide quem busca poder; qualquer um pode. |
| 2026-12-21 | Reivindicações são quadrados de 10 × 10 ao redor de uma fonte livre, para o recurso com menos governantes (pedra, madeira, trigo, água em caso de empate). |
| 2026-12-21 | Governantes armados reconhecem os territórios uns dos outros automaticamente, até que existam regras de conflito. Um território acaba com seu governante. |
| 2026-12-21 | Recursos com governante valem 5 e os livres valem 1, para todos; produtos valem seus insumos. |
| 2026-12-21 | Cada território tem um estoque ilimitado no centro: o governante o abastece e os compradores pagam nele. |
| 2026-12-21 | Compradores pagam com o menor excedente e não recebem troco; comida nunca é paga com comida, nem água com água. |
| 2026-12-21 | Só uma necessidade urgente sem outra saída leva os desarmados a trabalhar para um governante. Proteção, por enquanto, é acesso ao território e ao estoque. |
| 2026-12-21 | Trabalhadores coletam para o estoque do governante e retiram dele só a sua reserva. Não buscam poder enquanto empregados. |
| 2026-12-21 | Territórios crescem: um governante pode reivindicar, pessoalmente, mais um quadrado de 10 × 10 ao redor de uma fonte livre do seu recurso. |
| 2026-12-21 | Um governante mantém 20 unidades no estoque e volta para buscar bens quando não tem com o que pagar. |
| 2026-12-21 | O monopólio do pão só começa depois que um humano de outro território usa trigo para plantar; a partir daí, todos passam a negociar pão no lugar do próprio trigo. |
| 2026-12-21 | A pedra é finita (8 unidades por pedra); a água nunca acaba; árvores e trigo voltam a crescer depois da colheita. |
| 2026-12-21 | Um humano carrega até 10 unidades e mantém uma reserva de 2 águas e 2 trigos. |
| 2026-12-21 | A instituição econômica é fundada quando os quatro recursos brutos têm governantes, e sobrevive aos fundadores. |
| 2026-12-21 | Preço por escassez: unidades existentes em estoques e inventários; o mais abundante custa 1, os outros a quantidade do mais abundante dividida pela sua. |
| 2026-12-21 | Sob a instituição, o pão e a lança custam a soma dos insumos. |
| 2026-12-21 | Sob a instituição, trabalhadores não podem comprar pedra nem madeira. |
| 2026-12-21 | Sob a instituição, um governante estoca 20 vezes o preço do seu recurso, até 200. |
| 2026-12-21 | Uma reivindicação ou crescimento só acontece se o quadrado de 10 × 10 inteiro não tiver terra de ninguém, porque isso significaria conflito armado. |
| 2026-12-21 | Um governante cresce primeiro colado à própria terra, pelo maior retângulo que couber; uma parte separada exige um quadrado inteiro livre. |
| 2026-12-21 | Governantes oferecem o sustento (comida e água do estoque) em troca de trabalho; um humano desarmado aceita quando metade do seu tempo recente vai para pagar para sobreviver. |
| 2026-12-21 | Governantes de outros recursos plantam trigo no próprio território (até 4 plantas, túmulos primeiro); o primeiro plantio assim começa o monopólio do pão. |
| 2026-12-21 | Sob o monopólio, o trigo sai das trocas, e cada governante e seus trabalhadores assam o trigo do estoque em pão. |
| 2026-12-21 | A escassez conta cada pão como o seu trigo e a sua água. |
| 2026-12-21 | O monopólio vale para governantes e seus trabalhadores; humanos livres ainda pagam com trigo. |
| 2026-12-21 | Sob o monopólio, humanos livres podem pagar pão com trigo. |
| 2026-12-21 | Rivais sem trigo próprio e sem trigo livre compram sementes de humanos livres, do trigo além da reserva de comida. |
| 2026-12-21 | Um vendedor livre só entrega trigo da reserva de comida em troca de um alimento que alimente mais que o trigo. |
| 2026-12-21 | Trabalhadores podem se tornar desobedientes (3% vezes ambição mais dificuldade por decisão): escondem pedra e madeira, coletam para si, trocam em segredo e se armam. Um governante que vê a até 5 tiles confisca sua pedra e madeira e os expulsa. |
| 2026-12-21 | Um trabalhador armado se volta contra o seu governante; um armado sem terra livre desafia o governante mais próximo do que mais precisa. |
| 2026-12-21 | Lutas são vencidas com chance igual à parte de cada um na força (lança mais apoiadores armados); quem perde morre, e um desafiante que vence fica com o território inteiro. |
| 2026-12-21 | Confiança e lealdade são modeladas só como poder e interesse, nunca como sentimentos, memória ou reputação. |
| 2026-12-21 | O jogador não interfere: é a única consciência no mapa, e cabe a ele notar o que a sociedade simulada não tem. |
| 2026-12-21 | A força é individual (inata, dobrada pela lança, reduzida pela fome e pela sede); lutas são duelos em sequência, e quem está perto toma o lado que lhe dá mais ganho esperado. |
| 2026-12-21 | Governantes só armam guardas enquanto venceriam todos eles juntos; guardas escoltam, vigiam, lutam por interesse e podem se voltar contra o governante. |
| 2026-12-21 | Estoques vendem fiado a quem o governante ou os seus guardas venceriam (um guarda, só se o governante o venceria): o comprador paga o que tem e deve o resto, pagar a mais deixa crédito, e uma dívida vencida após 180 segundos é cobrada levando o que o devedor carrega e o resto em trabalho. As contas são do estoque. |
| 2026-12-21 | No primeiro calote a instituição econômica assume também o crédito: uma conta por humano válida em todos os estoques, e ninguém deve mais do que um trabalhador pagaria até a dívida vencer. Sem juros por enquanto. |
| 2026-12-22 | Um desobediente que não consegue coletar o que o seu governante não produz troca com um desobediente de outro governante, compra em segredo de outro estoque ou, por último, rouba da terra de outro governante, cujo dono ou guardas podem tomar de volta. Só fazer uma lança volta um trabalhador contra o governante. |
| 2026-12-22 | Governantes de outros recursos plantam trigo sem outro limite além do que podem dispensar (além da reserva e do estoque-alvo do estoque), e os trabalhadores colhem esse trigo para o estoque. |
| 2026-12-22 | Humanos nascem de uma fêmea e um macho, crescem seguindo a mãe e assumem a posição dela. O herdeiro de um governante é o filho macho mais velho, ou a filha mais velha sem filho macho; o governante emprega a mãe do herdeiro para criá-lo, arma primeiro o herdeiro crescido, e o território passa ao herdeiro só se ele for adulto e armado. |
| 2026-12-22 | O governante que não consegue coletar a pedra ou a madeira da lança do herdeiro compra o material, ou uma lança pronta, que os estoques só vendem a governantes. |
| 2026-12-22 | A simulação avança em passos fixos de 0,1 segundo, para que uma semente conte a mesma história a qualquer taxa de quadros, e o que acontece é registrado como eventos, de onde as contagens são lidas. |
| 2026-12-22 | O jogo abre num menu inicial onde se escolhe a semente. |
| 2026-12-22 | A concepção é uma chance enquanto um par bem alimentado fica perto, e a fêmea grávida sente fome e sede mais rápido. |
| 2026-12-22 | O governante obtém de outro governante o trabalho da mãe do herdeiro à força se for mais forte e, senão, paga o que o trabalho dela renderia. |
| 2026-12-22 | Dois governantes com o mesmo herdeiro são aliados enquanto ele vive: deixam-no onde está, defendem-se, vendem fiado um ao outro e o herdeiro pode herdar as duas terras. |
| 2026-12-22 | O herdeiro que herda uma segunda terra a unifica com a primeira: um território, os dois recursos, um estoque. Um território pode produzir mais de um recurso. |
| 2026-12-22 | Um território produz todo recurso com fonte dentro dele; só os reivindicados ou herdados contam como tendo governante. |
| 2026-12-22 | Flores se espalham até o número inicial; duas viram um adubo, que acelera o trigo 1,5 vez até a colheita. |
| 2026-12-22 | Sem teto para as flores: elas se espalham uma vez por minuto, e a colheita as contém; o adubo aparece sob o trigo. |
| 2026-12-22 | Território, economia e instituições movidos para `simulation/humanity/`. |
| 2026-12-22 | A instituição econômica é fundada pelos governantes que ganham parte da riqueza com preços por escassez, quando são mais fortes que os que perdem. |
| 2026-12-22 | A instituição exige equilíbrio de poder: pelo menos 3 governantes, uma compra entre governantes e nenhum governante capaz de vencer todos os outros. |
| 2026-12-22 | A instituição exige que um governante tenha perdido 40 comprando de outros governantes pelos preços por força, em vez de uma compra única. |
| 2026-12-22 | Governantes cujos herdeiros são da mesma linhagem, um pai ou mãe do outro, também são aliados. |
| 2026-12-22 | Um painel de história (H) conta toda mudança na ordem da sociedade e a primeira vez de cada evento comum. |
| 2026-12-22 | Na história, o número de um humano leva a cor do território a que pertencia naquele momento. |
| 2026-12-22 | A história nomeia os governantes pelo número; o monopólio do pão nomeia os governantes que reivindicaram o trigo. |
| 2026-12-22 | O topo da tela mantém só a semente, os vivos e os territórios; o resto vai para um painel de informações (I), e o tile sob o mouse para uma caixa ao lado dele. |
| 2026-12-22 | A caixa do mouse é organizada em blocos com título, um dado por linha. |
| 2026-12-22 | Um estoque é construído com 20 madeiras, em 2x2 tiles com uma porta abaixo; até lá guarda só 20 unidades do que é coletado para ele. |
| 2026-12-22 | A história conta toda gravidez e todo nascimento; a caixa do mouse mantém os pais de quem nasceu no mundo. |
| 2026-12-22 | Um clique põe um humano em foco, com contorno branco. |
| 2026-12-22 | Só clicar no humano em foco de novo, ou em outro humano, tira o foco dele. |
| 2026-12-22 | O acasalamento continua sem vínculo de par: qualquer macho alimentado por perto pode ser o pai. Vínculo de par e paternidade escolhida por interesse podem vir depois, como instituição. |
| 2026-12-22 | Entre os machos por perto, o pai é sorteado em proporção a força vezes ambição. |
| 2026-12-22 | A instituição é construída com 45 madeiras, divididas entre os fundadores pelo que ganham; os preços só vêm da escassez depois de construída. |
| 2026-12-22 | Sem trabalhador nem guarda que o estoque possa sustentar, o fundador leva a própria parte da madeira da instituição. |
| 2026-12-22 | Uma fêmea com ambição abaixo de 0,5 acasala com o primeiro macho por perto; a partir de 0,5, o pai é sorteado por força vezes ambição. |
| 2026-12-22 | A concepção ainda não tem regra de consanguinidade. |
| 2026-12-22 | Entre parentes, e quem criou uma criança, a concepção não é sorteada por 100 s depois de o mais novo crescer; um filho de parentes pode nascer reduzido, por isso governantes sem herdeiro recusam parentes e os outros recusam às vezes. |
| 2026-12-23 | Irmãos e meios-irmãos contam como parentes. |
| 2026-12-23 | Um trabalhador que aceitou o sustento não se ressente da primeira falta no estoque do governante: até o estoque voltar a sustentá-lo, pagar não soma dificuldade. |
| 2026-12-23 | Com todo o trigo que pode colher ainda verde, um humano espera ao lado da planta mais perto se ela amadurece antes de ele conseguir chegar à loja mais perto que vende comida. |
| 2026-12-23 | Só um humano com fome espera o trigo verde, não um que completa a reserva. |
| 2026-12-23 | Cenários: uma semente com mudanças no mapa, escolhidos pelo nome no menu; mudam o mapa, nunca as regras. |
| 2026-12-23 | O estoque tem sprite próprio, com a bandeira no telhado; o branco puro num sprite é reservado à cor do território, e a bandeira separada marca só estoques ainda não construídos. |
| 2026-12-23 | O prédio da instituição tem dois sprites, mercado e banco; o banco substitui o mercado quando a instituição assume o crédito. |
| 2026-12-24 | Cada um do par recusa a concepção com chance igual à própria dificuldade; sem dificuldade nada é sorteado. |
| 2026-12-24 | Ao partir para um lugar novo, o humano confere se a outra necessidade dura o caminho, e cuida dela primeiro se não durar. |
| 2026-12-24 | Os humanos sabem só o que veem, num retângulo de 40 tiles à frente, 20 para os lados e 10 para trás, e o que lembram; com uma necessidade, exploram quando não conhecem fonte que alcancem. |
| 2026-12-24 | Um humano só pega comida ou água de um estoque se chegar a ele antes de a necessidade acabar, e só vai a uma fonte se a necessidade também durar o tempo de coletar e mais um segundo. |
| 2026-12-24 | Uma guarda grávida que decide se voltar contra o governante espera o filho nascer, enquanto ainda for guarda dele. |
| 2026-12-26 | Um editor de mapas faz os cenários, que agora guardam o mapa inteiro: terreno, recursos e humanos com seus atributos. |
| 2026-12-26 | Um menu principal com Play, Create a custom map e Quit; Play mostra a semente separada dos mapas salvos. |
| 2026-12-26 | Partidas salvas: Continue e New game no menu principal, um menu de pausa no Esc; no máximo 10 partidas salvas e 10 mapas customizados, guardados na pasta do jogador. |
| 2026-12-26 | Configurações: a tela, o tamanho da janela, três volumes e o idioma, nos menus principal e de pausa. |
| 2026-12-26 | Som feito em código: bipes dos menus, marcos e trabalho dos humanos na tela, vento e chuva, uma faixa fixa para os menus e música composta a partir da semente de cada mundo. |
| 2026-12-26 | Idiomas: inglês, português e espanhol em todos os textos, incluindo a história, mudados em Settings. Partidas salvas antes são de outra versão. |
| 2026-12-26 | O vento e a chuva param enquanto o mundo está pausado com Espaço; a música continua. |
| 2026-12-26 | O mapa `lake`: o trecho da semente 966467917 onde #1, #2, #3, #5, #11 e #12 viviam na versão 1.1.1. Os mapas guardam números, pais, bens e territórios. |
| 2026-12-26 | Nomes de exibição, dados no editor com T e mostrados no lugar do número. `stones-east` deixa de vir com o jogo. |
| 2026-12-26 | Formas femininas em português e espanhol para textos sobre uma mulher: a governante, a trabalhadora, morta, herdeira, desafiadora. |
| 2026-12-27 | O tempo decorrido no canto superior direito da tela, com Paused ao lado; ele sai do painel de informações. |
| 2026-12-27 | `male.png`: os homens adultos são desenhados com o seu sprite, andando em dois passos, com contorno na cor do território. |
| 2026-12-27 | O sprite do homem vai para `characters/human/`; a camiseta fica na cor do território, o contorno só no foco, e a pele e o cabelo nos tons do humano, sorteados e herdados. |
| 2026-12-27 | O contorno do humano em foco é desenhado por cima do que o cobre. |
| 2026-12-27 | `female.png`: as mulheres adultas são desenhadas com o seu sprite, como os homens. |
| 2026-12-27 | `pregnant_female.png`: uma mulher grávida é desenhada com ele até o parto. |
| 2026-12-27 | A lança segurada de lado passa pela mão do sprite, 5 pixels mais perto do corpo. |
| 2026-12-27 | A lança em pé fica na mão, atrás do corpo quando de costas e coberta pelo que está na frente. |
| 2026-12-27 | Os sprites humanos se dividem em `adult/` (com `female/` guardando `female.png` e `pregnant.png`) e `child/`; os meninos são desenhados com `child/male.png`, e os passos de costas dos adultos começam pela outra perna. |
| 2026-12-27 | `child/female.png`: as meninas são desenhadas com o seu sprite; agora todo humano tem um. |
| 2026-12-27 | `wood_pile.png`: a madeira de uma loja em construção aparece na bandeira, e a pilha da instituição ganha o sprite, cada uma crescendo por quartos do custo. |
| 2026-12-27 | Os túmulos são desenhados com o chão: um humano que pisa num deles passa por cima. |
| 2026-12-27 | Atrás do que o cobre, o humano em foco mostra o contorno inteiro do sprite, com os cantos grossos e a linha entre as pernas, não só a borda da silhueta. |
| 2026-12-27 | `player.png` passa a se chamar `observer.png`, o nome que o código dá a ele. |
| 2026-12-27 | O mundo escurece 20% enquanto chove, aos poucos, em 3 segundos. |
| 2026-12-27 | A chuva vem sozinha, a partir da semente: a cada 10 a 20 minutos, por 2 a 5; R continua ligando e desligando. |
| 2026-12-27 | Um herdeiro, mesmo criança, veste a cor da terra que vai herdar. |
| 2026-12-27 | O que é coletado para um estoque é levado até a porta dele, nas mesmas 10 unidades das mãos das próprias coisas de quem carrega. |
| 2026-12-27 | Um governante só se envolve com outra pessoa além do primeiro amante se venceria esse amante armado; um pai espera o filho nascer antes de se voltar contra a governante. |
| 2026-12-27 | Quando o primeiro amante morre, o próximo toma o lugar dele. |
| 2026-12-27 | O lugar do primeiro amante morto passa na hora para o outro pai ou mãe do filho seguinte. |
| 2026-12-27 | Natal: no dia 25 de dezembro cai neve em vez de chuva e o mundo segue regras mais brandas, guardadas num arquivo próprio. |
| 2026-12-27 | Natal: um só amante para cada um e nenhum filho entre parentes próximos; uma escolha barrada nem é cogitada. |
| 2026-12-27 | Natal: sem monopólio do pão; um já começado fica suspenso pelo dia. |
| 2026-12-27 | O Natal vira uma mentalidade: cada pergunta é respondida pela mentalidade do próprio humano, depois pela do dia, depois pela padrão; no Natal qualquer um dá a qualquer um, e o trigo é plantado sem adubo e num túmulo só quando não se conhece outra casa. |
| 2026-12-27 | O que os mortos carregavam fica no túmulo, para ser retirado pelas regras da terra: para as necessidades e para o estoque primeiro, e no Natal só quando não há outro caminho. |
| 2026-12-27 | Um estoque guarda qualquer coisa: os governantes deixam lá qualquer sobra, separam o que tiram para pagar e, com trabalhadores, coletam a comida ou a água que falta; no Natal os trabalhadores também deixam as sobras. |
| 2026-12-27 | Modo decoração, no Tab ou no menu de pausa: só o mundo inteiro, e um novo quando ele fica vazio. |
| 2026-12-27 | A tecla N não cria mais um mundo novo durante a partida; um novo jogo começa pelo menu principal. |
| 2026-12-27 | Humanos destros e canhotos: a lança fica na mão do próprio humano, atrás do corpo quando essa mão está do lado de lá; metade dos primeiros humanos é canhota, e os filhos herdam como os tons. |
| 2026-12-27 | Os governantes só plantam onde viram terra livre, até onde lembram. |
| 2026-12-27 | A chuva cai em riscos feitos da folha da água, sob os respingos, e a neve em pixels brancos únicos, da mesma folha. |
| 2026-12-27 | `scripts/measure.py` mede a simulação e a compara com uma referência guardada em `scripts/reference/`. |
| 2026-12-28 | Um teste mantém a versão das partidas salvas em dia com a forma do que guardam. |
| 2026-12-28 | A ferramenta de medição mostra a parte do tempo gasta em cada objetivo, e a referência a guarda. |
| 2026-12-28 | A ordem em que um humano decide vira uma lista nomeada de etapas, `DECISIONS`, na mesma ordem de antes. |
| 2026-12-28 | A ferramenta de medição mostra como cada contagem se espalha entre as sementes. |
| 2026-12-28 | O sprite do mercado substitui o prédio desenhado em código; o banco também o mostra até ter o seu. |
| 2026-12-28 | `scripts/test.py` roda os testes um arquivo por processador de cada vez, na metade do tempo; a CI também os roda assim. |
| 2026-12-28 | Testada e recusada: um humano que vinha de mais de 10 tiles buscar trigo e o achava colhido esperava ali o trigo amadurecer. Em 16 mundos de uma hora, deixou 272 vivos e 32 mortos de fome, contra 322 e 12; esperando só com fome, sem trigo maduro a até 10 tiles e se a planta amadurecesse antes de dar para chegar ao trigo maduro mais próximo, deixou 316 vivos e 16 mortos de fome, contra 337 e 14 sem ela. |
| 2026-12-28 | Um humano livre com comida e água longe de casa a deixa, e faz a casa onde esteve bem alimentado pela última vez. |
| 2026-12-28 | A ferramenta de medição conta as mortes por causa. |
| 2026-12-28 | Qualquer um planta trigo onde cultiva quando as plantas que conhece ali são menos de uma para cada um que alimenta. |
| 2026-12-28 | Um governante é dono de todo recurso com fonte na sua terra, e só ali: o que as terras produzem é o que tem governante. |
| 2026-12-29 | O humano come e bebe o que carrega além da reserva até encher, perdendo o que passa de 100; no Natal, só o que cabe. Guarda o que paga uma dívida ou uma compra, e a sobra para vender enquanto ela está cara; depois do monopólio do pão, só os desobedientes guardam trigo para vender. |
| 2026-12-29 | A reserva conta uma unidade a mais de comida e de água para cada criança criada, e no Natal quem cria volta a uma criança com fome ou sede fora de alcance. No Natal as crianças mortas caíram de 9 para 6; num dia comum ainda morrem 35, 26 de sede, a maioria com quem as cria fora de alcance: cuidar em qualquer dia é a questão aberta. |
| 2026-12-29 | Os testes que rodam um mundo inteiro rodam pelo menos 20 minutos dele. |
| 2026-12-29 | Um humano livre que ficou sem casa e depois volta a ser livre de um governante conta o tempo sem casa a partir daí e se assenta de novo; antes, nunca se assentava. |
| 2026-12-31 | O sprite do mercado é simétrico: a coluna da esquerda tinha a madeira clara e a escura trocadas em três linhas. |
| 2026-12-31 | Uma release publicada recebe o jogo gerado para Windows, macOS e Linux, um executável único compactado para cada, anexado por um workflow. |
| 2026-12-31 | Um jogo salvo que não pode ser lido mostra o aviso só para os erros de ler um arquivo: um quebrado, um cortado ou um de outra versão. Qualquer outro erro é um defeito e para o jogo, em vez de passar por um jogo salvo quebrado. |
| 2026-12-31 | `python main.py <semente>` abre o mundo dessa semente, sem o menu, como faz o modelo de jogo das convenções. |
| 2026-12-31 | O projeto segue o modelo de jogo das convenções: pygame-ce 2.5.9 e ruff fixados com seus hashes, toda classe e função pública documentada, ruff no CI e as actions dos workflows fixadas por commit, com permissão só de leitura. O gatilho de push continua em toda branch, para o trabalho enviado fora da main seguir testado. |
