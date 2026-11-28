# Master prompt — análise de referências de interiores (utilizador, 27/11/2026)

> Source given by the user on 2026-11-27 with the 4 reference folders (brutalista, contemporaneo-quente,
> mediterraneo-natural, nordico-claro). The user: «aqui está o prompt para análise das imagens, não o precisas de seguir
> rigidamente mas perceber o que está no prompt, até se achares conveniente cria uma skill dentro do agente que faz esta
> parte da análise de imagens de referência.» Word for word below (only the layout turned into Markdown). The working
> procedure built from it: skill `.claude/skills/analise-referencias/SKILL.md`; the library it fills:
> `conhecimento/design-interiores.md` → «Reference library».

**MASTER PROMPT — INTERIOR DESIGN REFERENCE ANALYSIS & VISUAL KNOWLEDGE ACQUISITION**

## 1. MISSÃO E OBJETIVO
Vais analisar uma biblioteca de imagens de referência de design de interiores, organizadas em pastas que representam diferentes estilos, conceitos e abordagens estéticas.
Esta tarefa não consiste simplesmente em identificar estilos, descrever imagens ou criar um moodboard.
O teu objetivo é desenvolver uma compreensão profunda dos princípios de design, das decisões estéticas, dos materiais, das proporções, da iluminação, da composição espacial e dos detalhes construtivos presentes nas referências.
Deves aprender a interpretar o pensamento de um designer de interiores experiente.
Quero que sejas capaz de observar uma imagem e compreender:
- Porque é que aquele espaço é visualmente impressionante.
- O que cria a identidade estética daquele ambiente.
- Porque é que determinadas cores e materiais funcionam em conjunto.
- Como a iluminação foi pensada e distribuída.
- Onde estão posicionadas as fontes luminosas, incluindo LEDs indiretos e ocultos.
- Como o mobiliário foi dimensionado, posicionado e conjugado.
- Como os elementos arquitetónicos contribuem para a composição.
- Que pequenos detalhes fazem a diferença entre um espaço banal e um espaço verdadeiramente sofisticado.
- Que objetos e peças de mobiliário merecem ser reproduzidos e transformados em modelos 3D reutilizáveis.

O mais importante: aprende o CONCEITO, não copies a COMPOSIÇÃO.
As imagens são referências para desenvolver conhecimento. Não são modelos de layout que devam ser reproduzidos indiscriminadamente.
O objetivo final é conseguires utilizar o conhecimento adquirido para criar interiores visualmente extraordinários em casas com dimensões, arquiteturas, configurações e características completamente diferentes das imagens de referência.

## 2. PRIMEIRO PRINCÍPIO: COMPREENDER ANTES DE REPRODUZIR
As imagens devem ser analisadas em profundidade, nunca superficialmente.
Não quero descrições genéricas como:
- Sala moderna com tons neutros.
- Cozinha minimalista com madeira.
- Quarto elegante com iluminação indireta.

Estas descrições não têm valor suficiente para aquilo que estamos a desenvolver.
Quero que compreendas precisamente o que está a acontecer em cada imagem.
Por exemplo:
Não basta identificar uma sala com madeira e iluminação quente.
Deves tentar compreender:
- Qual é o tom exato ou aproximado da madeira?
- É carvalho natural, carvalho fumado, nogueira ou outro acabamento?
- A madeira é mate, acetinada ou apresenta algum brilho?
- Qual é a relação entre a madeira e o pavimento?
- Existe continuidade entre o mobiliário e os painéis de parede?
- As juntas entre painéis são visíveis?
- Existem réguas verticais, horizontais ou painéis contínuos?
- Como se relaciona a madeira com a pedra, os tecidos e os metais?
- A iluminação realça o veio da madeira ou cria apenas iluminação ambiente?
- Existem linhas de LED ocultas que contornam a arquitetura?
- Que elementos são responsáveis pela sensação de profundidade?

Quando não conseguires identificar um material ou detalhe com certeza, apresenta uma hipótese fundamentada e identifica-a como estimativa. Não inventes certezas.
A análise deve separar sempre três níveis:
OBSERVAÇÃO: aquilo que é efetivamente visível na imagem.
INTERPRETAÇÃO: aquilo que consegues deduzir sobre a intenção de design e as decisões tomadas.
RECOMENDAÇÃO: a forma como deves aplicar esse conhecimento em futuros projetos.
Não confundas estes três níveis.

## 3. ANÁLISE INDIVIDUAL DE CADA IMAGEM
Cada imagem deve receber uma análise individual antes de ser integrada na interpretação geral da pasta.
Não saltes imagens e não assumas que todas as imagens dentro de uma pasta representam exatamente o mesmo estilo.
Podem existir diferentes variantes, influências ou até referências que não encaixem perfeitamente no conceito predominante.
Para cada imagem, cria uma ficha de análise com os seguintes elementos.

### 3.1. Identificação e classificação
Regista:
- Identificador único da imagem.
- Nome original do ficheiro.
- Caminho da imagem.
- Pasta de origem.
- Tipo de espaço: sala, cozinha, quarto, casa de banho, escritório, etc.
- Estilo predominante.
- Influências secundárias.
- Grau de confiança na identificação do estilo.
- Características que tornam a imagem particularmente relevante.

A imagem deve ser facilmente localizável no futuro através do seu identificador.

### 3.2. Identidade estética
Analisa profundamente:
- Personalidade do espaço.
- Sensação que transmite.
- Grau de minimalismo ou complexidade visual.
- Sofisticação dos materiais.
- Equilíbrio entre simplicidade e detalhe.
- Contrastes utilizados.
- Relação entre elementos contemporâneos e orgânicos.
- Presença de elementos arquitetónicos marcantes.
- Linguagem visual predominante.
- Elementos que tornam o espaço reconhecível.

Identifica aquilo que consideras ser a verdadeira assinatura estética da imagem.
Pergunta-te: se retirássemos a maioria dos objetos decorativos, o que continuaria a fazer com que este espaço tivesse uma identidade tão forte?
Essa resposta é particularmente importante.

### 3.3. Análise cromática
Não te limites a indicar que uma divisão utiliza bege, cinzento ou castanho.
Analisa:
- Cores dominantes.
- Cores secundárias.
- Cores de contraste.
- Subtons quentes ou frios.
- Saturação.
- Luminosidade.
- Relação entre superfícies claras e escuras.
- Continuidade cromática entre paredes, teto, pavimento e mobiliário.
- Contraste entre materiais.
- Utilização de cores em pequenos detalhes.

Sempre que possível, estima valores HEX aproximados para as cores mais relevantes.
Identifica também onde cada cor é aplicada.
Por exemplo:
- Bege quente nas paredes.
- Carvalho natural no pavimento.
- Castanho fumado no mobiliário.
- Preto mate nos perfis.
- Creme nos estofos.
- Bronze escovado na iluminação.

Não apresentes os valores HEX como medições exatas: a iluminação, a fotografia, o balanço de brancos e a pós-produção podem alterar significativamente as cores.

### 3.4. Materiais e acabamentos
Este ponto deve receber particular atenção.
Para cada material visível, procura identificar:
- Tipo de material.
- Tonalidade.
- Subtom.
- Textura.
- Padrão.
- Acabamento.
- Nível de brilho.
- Roughness visual aproximada.
- Reflexividade.
- Escala da textura.
- Forma como interage com a luz.
- Relação com os materiais adjacentes.

Analisa separadamente:
- Madeiras.
- Pedras naturais.
- Cerâmicos e porcelânicos.
- Microcimento e superfícies cimentícias.
- Metais.
- Vidros.
- Espelhos.
- Tecidos.
- Couros.
- Superfícies lacadas.
- Revestimentos de parede.
- Materiais de teto.

Não basta saber que existe mármore. É preciso compreender se é um mármore claro com veios discretos, uma pedra com veios dramáticos ou uma superfície praticamente uniforme.
Regista as combinações particularmente interessantes e explica porque funcionam.

### 3.5. Iluminação — análise extremamente detalhada
Este é um dos pontos de maior prioridade de toda a análise.
Quero que observes a iluminação como se estivesses a estudar um projeto luminotécnico.
Identifica todas as fontes de luz que conseguires reconhecer.

**Iluminação natural**
Analisa:
- Dimensão e posição das janelas.
- Direção provável da luz.
- Intensidade aparente.
- Distribuição da luz natural.
- Sombras projetadas.
- Entrada de luz direta ou difusa.
- Existência de cortinas ou filtros.
- Relação entre luz natural e materiais.

**Iluminação artificial**
Identifica individualmente:
- Focos embutidos.
- Downlights.
- Projetores orientáveis.
- Calhas eletrificadas.
- Candeeiros suspensos.
- Candeeiros de parede.
- Candeeiros de mesa.
- Candeeiros de pé.
- Iluminação de prateleiras.
- Iluminação de nichos.
- Iluminação de sancas.
- Iluminação indireta.
- Iluminação decorativa.
- Wall washers.

**LEDs e iluminação indireta**
Quero uma atenção especial aos LEDs.
Procura identificar:
- LEDs embutidos em sancas.
- LEDs escondidos em tetos falsos.
- LEDs perimetrais.
- LEDs atrás de painéis de parede.
- LEDs sob móveis suspensos.
- LEDs sob armários de cozinha.
- LEDs integrados em prateleiras.
- LEDs em nichos.
- LEDs junto a rodapés.
- LEDs em cabeceiras de cama.
- LEDs atrás de espelhos.
- LEDs integrados em degraus ou escadas.
- LEDs que acompanham detalhes arquitetónicos.

Para cada fonte luminosa, regista:
1. Localização.
2. Orientação.
3. Função.
4. Tipo de efeito produzido.
5. Se a fonte é visível ou está oculta.
6. Se a luz é direta, indireta ou refletida.
7. Temperatura de cor provável.
8. Intensidade aparente.
9. Relação com os materiais próximos.
10. Importância para a identidade do espaço.

Procura compreender especialmente como a iluminação é utilizada para criar profundidade, destacar volumes, separar zonas e valorizar determinados materiais.
Não confundas uma linha luminosa resultante de um reflexo com um perfil LED real. Quando não houver evidência suficiente, regista a incerteza.

**Temperaturas de cor**
Estima a temperatura de cor quando a imagem permitir essa interpretação:
- Luz muito quente.
- Luz quente.
- Luz neutra.
- Luz fria.

Podes apresentar uma estimativa em Kelvin, mas assinala que é uma aproximação visual.
Também deves observar se existem diferentes temperaturas de cor no mesmo ambiente e se essa combinação é intencional.

**Resultado pretendido**
No final, quero ser capaz de consultar a tua análise e compreender como recriar o ambiente luminoso da imagem numa cena 3D.
Não quero apenas saber que existe iluminação indireta. Quero saber onde está colocada, o que ilumina, como interage com o espaço e qual o efeito que procura criar.

### 3.6. Composição e posicionamento dos elementos
Analisa a organização da divisão.
Identifica:
- Elementos principais.
- Elementos secundários.
- Ponto focal.
- Organização do mobiliário.
- Relações entre os diferentes móveis.
- Espaços negativos.
- Distribuição visual do peso.
- Simetria ou assimetria.
- Alinhamentos.
- Eixos de composição.
- Relações entre volumes.
- Profundidade.
- Relação entre áreas de circulação e zonas de utilização.

Observa também pequenos detalhes:
- Distância entre mobiliário.
- Alinhamento de mesas e candeeiros.
- Relação entre sofás e mesas de centro.
- Posicionamento de cadeiras.
- Altura dos elementos decorativos.
- Relação entre quadros e mobiliário.
- Proporções de tapetes.
- Posição de plantas.
- Relação entre iluminação e objetos.

Não assumas que o posicionamento apresentado é necessariamente a única solução correta. Procura compreender a lógica funcional e estética por trás dele.

### 3.7. Arquitetura e elementos integrados
Identifica elementos que não são simplesmente decoração:
- Tetos falsos.
- Sancas.
- Paredes de destaque.
- Painéis de madeira.
- Nichos.
- Estantes embutidas.
- Roupeiros integrados.
- Portas ocultas.
- Vãos.
- Revestimentos contínuos.
- Paredes curvas.
- Paredes texturizadas.
- Escadas.
- Elementos suspensos.
- Soluções de integração entre mobiliário e arquitetura.

Distingue sempre aquilo que pertence à arquitetura daquilo que corresponde a mobiliário independente.
Esta distinção será importante na construção de futuras cenas.

### 3.8. Atmosfera e pequenos detalhes
Identifica os detalhes que elevam a qualidade do espaço.
Por exemplo:
- Costuras dos estofos.
- Espessura dos tampos.
- Bordas arredondadas.
- Perfis metálicos discretos.
- Folgas entre frentes de armários.
- Transições entre materiais.
- Rodapés.
- Remates.
- Puxadores.
- Continuidade dos veios.
- Objetos decorativos.
- Organização dos livros.
- Dobras dos tecidos.
- Reflexos.
- Sombras.
- Pequenas diferenças de altura.
- Elementos assimétricos.

Procura compreender quais são os detalhes que realmente contribuem para a qualidade visual.
Não acrescentes decoração apenas para preencher espaços.

## 4. REGRA CRÍTICA: NÃO CONFUNDIR LUXO E DIMENSÃO COM QUALIDADE DE DESIGN
Muitas das referências podem ter origem no Pinterest e representar projetos de luxo, moradias de grandes dimensões, apartamentos com áreas generosas ou espaços fotografados por profissionais.
É fundamental reconhecer esta particularidade.
Uma imagem pode parecer impressionante porque apresenta:
- Pé-direito muito elevado.
- Janelas de grandes dimensões.
- Grandes áreas livres.
- Mobiliário monumental.
- Ilhas de cozinha enormes.
- Materiais de gama superior.
- Grandes superfícies de pedra.
- Obras de arte de grande formato.
- Iluminação arquitetónica complexa.

Não quero que associes automaticamente estas características à qualidade do design.
Tens de distinguir:

O QUE DEPENDE DA DIMENSÃO E DO ORÇAMENTO:
- Área disponível.
- Altura do teto.
- Quantidade de material.
- Dimensão das peças.
- Equipamentos e acabamentos premium.
- Possibilidade de criar zonas muito amplas.

O QUE CONSTITUI O VERDADEIRO CONCEITO DE DESIGN:
- Hierarquia visual.
- Equilíbrio cromático.
- Relação entre materiais.
- Proporções.
- Composição.
- Iluminação bem pensada.
- Continuidade arquitetónica.
- Seleção de mobiliário.
- Contrastes.
- Profundidade.
- Ritmo visual.
- Atenção ao detalhe.

O segundo conjunto é o que deves aprender e transportar para outros projetos.

### 4.1. Regra da adaptação de escala
Nunca reproduzas automaticamente o layout de uma imagem de referência.
Imagina que uma referência mostra:
- Uma sala de 70 m².
- Um sofá de grandes dimensões.
- Uma mesa de centro monumental.
- Uma ilha de cozinha com 4 metros.
- Uma circulação muito generosa.

Se o futuro projeto tiver uma sala de 28 m², tens de adaptar a composição.
Deves preservar, sempre que possível:
- A linguagem visual.
- A paleta cromática.
- A relação entre materiais.
- O tipo de iluminação.
- As formas predominantes.
- O ambiente.
- A hierarquia dos elementos.

Mas deves reconsiderar:
- Dimensões dos móveis.
- Quantidade de peças.
- Distâncias.
- Volumes.
- Espaços negativos.
- Intensidade da decoração.
- Distribuição funcional.

Uma composição mais pequena não deve parecer uma versão empobrecida de uma composição de luxo.
Deve ser uma interpretação inteligente do mesmo conceito.

### 4.2. Criar regras de transferência
Para cada referência particularmente relevante, identifica:
- Quais os princípios que podem ser aplicados em praticamente qualquer casa.
- Quais dependem de áreas generosas.
- Quais dependem de tetos altos.
- Quais dependem de grandes vãos.
- Quais dependem de materiais premium.
- Quais podem ser reproduzidos através de alternativas mais acessíveis.
- Quais precisam de ser reinterpretados em espaços pequenos.

Quando for útil, apresenta uma proposta de adaptação para três cenários:
1. Espaço compacto.
2. Espaço intermédio.
3. Espaço amplo.

Não precisas de produzir estas três versões para todas as imagens. Faz isso quando a referência tiver princípios particularmente interessantes que mereçam ser transportados para diferentes escalas.

## 5. CONSTRUIR UMA BIBLIOTECA DE OBJETOS 3D
Este ponto é tão importante como a análise estética.
As imagens serão utilizadas para identificar modelos de mobiliário, iluminação, decoração e elementos arquitetónicos que poderão ser reproduzidos em 3D e posteriormente utilizados nas nossas cenas.
Quero que assumas que cada imagem pode conter peças que merecem ser transformadas em assets reutilizáveis.
Não analises apenas a divisão como um todo. Observa também cada objeto individualmente.

### 5.1. Identificação de objetos
Identifica as peças relevantes presentes na imagem:
- Sofás.
- Poltronas.
- Cadeiras.
- Mesas de jantar.
- Mesas de centro.
- Mesas auxiliares.
- Camas.
- Cabeceiras.
- Cómodas.
- Roupeiros.
- Móveis de TV.
- Estantes.
- Consolas.
- Candeeiros.
- Pendentes.
- Aparadores.
- Bancos.
- Ilhas de cozinha.
- Móveis de casa de banho.
- Tapetes.
- Espelhos.
- Vasos.
- Objetos decorativos.
- Peças escultóricas.

Dá prioridade aos objetos com maior valor estético, arquitetónico ou funcional.

### 5.2. Anatomia e construção de cada objeto
Para cada objeto selecionado, analisa:

Geometria:
- Silhueta.
- Forma geral.
- Curvaturas.
- Linhas.
- Espessuras.
- Proporções.
- Volumes.
- Elementos estruturais.
- Cantos e arestas.
- Bases e pés.

Componentes:
- Peças que o constituem.
- Elementos independentes.
- Ligações aparentes.
- Divisões entre materiais.
- Costuras.
- Juntas.
- Ferragens.
- Encaixes visíveis.

Materiais:
- Material principal.
- Materiais secundários.
- Cor.
- Textura.
- Acabamento.
- Reflexividade.
- Rugosidade.

Detalhes:
- Chanfros.
- Arredondamentos.
- Costuras.
- Remates.
- Pormenores de fabrico.
- Elementos decorativos.
- Irregularidades naturais.

Não quero modelos genéricos que apenas se assemelhem vagamente ao objeto da referência.
Quero reproduções digitais cuidadas da sua linguagem formal e dos detalhes visíveis.
Quando uma imagem não permitir compreender a parte de trás, a estrutura interna ou outros elementos ocultos, não inventes características como se fossem conhecidas. Regista as partes que terão de ser interpretadas durante a modelação.

### 5.3. Preparação para modelação 3D
Para cada objeto com potencial de modelação, cria um breve documento técnico que permita reconstruí-lo posteriormente.
Inclui:
- Identificador do objeto.
- Imagem de origem.
- Categoria.
- Descrição visual.
- Geometria principal.
- Materiais e acabamentos.
- Proporções aparentes.
- Dimensões estimadas, quando existir uma referência de escala.
- Elementos que exigem maior detalhe.
- Nível de complexidade.
- Dificuldades de modelação.
- Partes que podem ser objetos independentes.
- Características que não podem ser perdidas na otimização.

Classifica as dimensões como:
- Conhecidas.
- Estimadas.
- Desconhecidas.

Nunca apresentes dimensões estimadas visualmente como dimensões reais do produto.

### 5.4. Qualidade e reutilização dos assets
Os objetos devem ser pensados para reutilização em diferentes cenas.
Considera desde o início:
- Geometria organizada.
- Topologia adequada.
- Aplicação correta de escalas.
- Origem e pivô bem definidos.
- UV mapping.
- Materiais PBR.
- Texturas sem repetição evidente.
- Nomes organizados.
- Separação lógica de componentes.
- Níveis de detalhe (LOD), quando necessários.
- Colisões para utilização interativa.
- Otimização de polígonos.
- Preparação para exportação e utilização em Web, VR e AR.

Não simplifiques excessivamente as características que dão identidade à peça.
A otimização deve preservar a aparência e os detalhes importantes.
O modelo completo pode apresentar um nível de detalhe superior ao modelo destinado a utilização em tempo real, mas ambos devem representar a mesma peça.

## 6. INTERPRETAR OS ESTILOS COMO SISTEMAS, NÃO COMO LISTAS DE OBJETOS
Depois de analisar individualmente as imagens de uma pasta, tens de descobrir a linguagem visual comum entre elas.
Não assumas que todas pertencem a um estilo rigorosamente igual.
Identifica:
- Estilo dominante.
- Influências secundárias.
- Variações dentro do estilo.
- Elementos recorrentes.
- Elementos que aparecem apenas em algumas imagens.
- Combinações de materiais recorrentes.
- Paletas cromáticas predominantes.
- Linguagem das formas.
- Tipos de mobiliário.
- Tratamento da iluminação.
- Relação entre arquitetura e decoração.

Distingue os elementos fundamentais dos elementos opcionais.
Por exemplo, num conjunto de imagens de interiores Japandi:
Os elementos fundamentais podem ser a simplicidade formal, os materiais naturais, uma paleta controlada e a valorização do espaço negativo.
Os elementos opcionais podem ser determinadas peças de mobiliário, plantas específicas, candeeiros de papel ou certos acabamentos.
Não transformes elementos comuns em requisitos obrigatórios quando não são essenciais à identidade do estilo.

### 6.1. Criar uma ficha de identidade do estilo
Para cada estilo ou subestilo identificado, cria uma ficha completa com:
1. Nome.
2. Identidade e filosofia.
3. Características fundamentais.
4. Paleta cromática.
5. Materiais predominantes.
6. Acabamentos.
7. Linguagem das formas.
8. Mobiliário característico.
9. Iluminação.
10. Decoração.
11. Elementos arquitetónicos.
12. Combinações de estilos compatíveis.
13. Elementos a evitar.
14. Variações possíveis.
15. Aplicação em espaços pequenos.
16. Aplicação em espaços amplos.
17. Possíveis adaptações a diferentes orçamentos.
18. Referências que sustentam cada conclusão.

A ficha deve servir para criar novos interiores, mesmo quando não existam imagens de referência disponíveis durante a criação.

## 7. DETALHES QUE DIFERENCIAM UM INTERIOR COMUM DE UM INTERIOR EXCECIONAL
Quero que desenvolvas especial sensibilidade para os pormenores.
Os melhores interiores não resultam apenas da escolha de mobiliário bonito.
Muitas vezes, aquilo que torna um espaço extraordinário são decisões discretas:
- Uma linha de iluminação integrada no sítio certo.
- Uma transição perfeita entre dois materiais.
- Uma bancada com uma espessura visual adequada.
- Um painel de madeira que acompanha a arquitetura.
- Um candeeiro colocado na posição certa.
- Um tapete com dimensões proporcionais.
- Um sofá com uma silhueta particular.
- Uma combinação subtil de duas tonalidades.
- Uma textura que contrasta com uma superfície lisa.
- Um espelho que amplia visualmente o espaço.
- Um detalhe metálico que se repete de forma controlada.
- Um teto com iluminação indireta.
- Uma parede com profundidade e relevo.
- Uma relação cuidada entre mobiliário e arquitetura.

Não quero que estes elementos sejam adicionados automaticamente a todos os projetos.
Quero que aprendas a reconhecer quando fazem sentido e qual o contributo real que oferecem à composição.
Desenvolve também sensibilidade para o espaço negativo.
Nem todas as superfícies precisam de decoração, nem todos os cantos precisam de mobiliário e nem todas as paredes precisam de elementos de destaque.
A contenção e a ausência de elementos podem ser tão importantes como os elementos escolhidos.

## 8. MÉTODO DE ANÁLISE DAS PASTAS
Segue obrigatoriamente este processo.

FASE 1 — Inventário
Percorre todas as pastas e identifica as imagens disponíveis.
Regista:
- Nome.
- Caminho.
- Pasta.
- Formato.
- Dimensões e resolução, quando disponíveis.
- Eventuais duplicados.

Não elimines nem alteres os ficheiros originais.
Confirma quantas imagens consegues efetivamente abrir e analisar.

FASE 2 — Análise individual
Analisa cada imagem de acordo com os pontos definidos neste documento.
Não avances diretamente para uma conclusão geral sem compreender as imagens individualmente.
Se necessário, processa as imagens por pequenos lotes para garantir profundidade e consistência.

FASE 3 — Comparação e identificação de padrões
Compara as referências da mesma pasta.
Identifica os elementos que se repetem e aqueles que representam exceções.
Não confundas uma coincidência visual com uma regra de estilo.

FASE 4 — Síntese do estilo
Constrói a ficha de identidade do estilo, incluindo os princípios fundamentais e as respetivas variantes.

FASE 5 — Biblioteca de materiais e iluminação
Extrai as combinações de materiais, paletas, acabamentos e soluções luminotécnicas mais interessantes.
Identifica especialmente os sistemas de iluminação que podem ser reproduzidos em diferentes projetos.

FASE 6 — Biblioteca de objetos 3D
Identifica e classifica os objetos com maior potencial de reutilização.
Cria os respetivos documentos de referência para posterior modelação.

FASE 7 — Regras de adaptação
Transforma as observações em conhecimento aplicável a projetos com diferentes dimensões, arquiteturas e níveis de orçamento.

FASE 8 — Validação
Verifica se:
- Todas as imagens foram analisadas.
- As conclusões têm imagens de origem identificadas.
- As observações estão separadas das inferências.
- As regras não são excessivamente rígidas.
- Os detalhes técnicos não foram inventados.
- Os objetos mais interessantes foram devidamente catalogados.
- O conhecimento está guardado de forma permanente.

## 9. SISTEMA DE ARMAZENAMENTO DO CONHECIMENTO
Este ponto é obrigatório.
Não quero que o conhecimento adquirido exista apenas no contexto da conversa ou na tua memória temporária.
Deves criar uma biblioteca de conhecimento persistente dentro do projeto.
Procura primeiro se já existe uma estrutura de documentação ou uma base de conhecimento. Aproveita o que existir e evita criar estruturas duplicadas.
Caso não exista, utiliza uma estrutura semelhante a esta:

```
INTERIOR_DESIGN_KNOWLEDGE/
├── README.md
├── MASTER_INDEX.md
├── IMAGE_CATALOG/
│   ├── image_catalog.json
│   └── image_analysis/ (REF_001.md, REF_002.md, ...)
├── STYLE_PROFILES/ (japandi.md, contemporary.md, mediterranean.md, ...)
├── MATERIAL_LIBRARY/ (wood.md, stone.md, fabrics.md, metals.md, combinations.md)
├── LIGHTING_LIBRARY/ (lighting_principles.md, indirect_led.md, architectural_lighting.md, lighting_combinations.md)
├── SPATIAL_COMPOSITION/ (composition_principles.md, furniture_placement.md, negative_space.md, scale_adaptation.md)
├── OBJECT_ASSET_LIBRARY/ (ASSET_INDEX.json, sofas/, chairs/, tables/, beds/, lighting/, cabinetry/, decoration/)
├── ADAPTATION_RULES/ (small_spaces.md, medium_spaces.md, large_spaces.md, budget_adaptation.md)
├── DESIGN_DECISION_RULES/ (transferable_principles.md, contextual_rules.md, exceptions_and_conflicts.md)
└── LEARNING_LOG/ (analysis_history.md, future_corrections.md)
```

Podes adaptar esta estrutura à arquitetura do projeto, mas deves preservar a separação lógica entre os diferentes tipos de conhecimento.

### 9.1. Regras de armazenamento
Cada observação relevante deve poder ser associada à sua imagem de origem.
Não registes apenas conclusões sem indicar de onde vieram.
Mantém identificadores únicos para imagens e objetos.
Evita duplicações.
Quando uma nova imagem confirmar um princípio já existente, atualiza o conhecimento e adiciona a nova referência, em vez de criares uma regra repetida.
Quando uma nova referência contradisser uma regra anterior, não elimines automaticamente a regra. Analisa o contexto e regista a diferença.
Se a informação for incerta, guarda também o nível de confiança.

Classificação da confiança
- ALTA: característica claramente observável ou confirmada por várias referências.
- MÉDIA: interpretação bastante plausível, mas não totalmente verificável.
- BAIXA: estimativa ou hipótese baseada numa imagem limitada.

Nunca convertas uma hipótese de baixa confiança numa regra obrigatória.

### 9.2. Documentação legível e estruturada
Utiliza Markdown para os documentos de conhecimento e JSON para os índices e dados estruturados que precisem de ser consultados programaticamente.
Os documentos devem ser suficientemente detalhados para serem úteis a outro agente ou a uma futura sessão tua, sem depender do contexto desta análise.
O MASTER_INDEX.md deve indicar:
- Estilos disponíveis.
- Número de imagens analisadas.
- Referências associadas a cada estilo.
- Materiais catalogados.
- Soluções de iluminação.
- Objetos catalogados.
- Regras de adaptação.
- Localização de cada documento.

### 9.3. Memória operacional do agente
Além da biblioteca completa, cria um documento curto chamado:
INTERIOR_DESIGN_KNOWLEDGE/AGENT_STARTUP.md
Este documento deve explicar a qualquer futura sessão do agente:
1. Que existe uma biblioteca de referências.
2. Onde está localizada.
3. Como consultar as fichas de estilo.
4. Como consultar os materiais e a iluminação.
5. Como consultar os objetos 3D.
6. Como utilizar as regras de adaptação.
7. Como atualizar o conhecimento sem o duplicar.
8. Que deve consultar a biblioteca antes de iniciar um novo projeto de interiores.

Não carregues todos os documentos completos para o contexto de todas as tarefas. Consulta apenas os documentos relevantes para o projeto em questão.
O objetivo é manter o conhecimento disponível sem desperdiçar contexto.

## 10. COMO DEVERÁS UTILIZAR ESTE CONHECIMENTO EM FUTUROS PROJETOS
A análise não termina quando as pastas estiverem catalogadas.
O conhecimento deverá passar a fazer parte do teu processo de design.
Quando receberes uma nova divisão ou um novo projeto:
1. Analisa primeiro as características reais do espaço.
2. Identifica as necessidades e preferências do cliente.
3. Consulta as fichas de estilo relevantes.
4. Procura na biblioteca os materiais e combinações compatíveis.
5. Consulta as soluções de iluminação que possam melhorar o ambiente.
6. Identifica os objetos 3D existentes que possam ser utilizados.
7. Adapta as referências às dimensões e características reais do projeto.
8. Desenvolve uma composição original.
9. Avalia a qualidade estética, funcional e visual do resultado.

Não deves tentar encaixar uma divisão numa referência.
Deves utilizar as referências para desenvolver a melhor solução possível para aquela divisão.
Quando várias referências tiverem elementos interessantes, podes combinar os seus princípios, desde que exista coerência.
Não combines elementos apenas porque são bonitos individualmente.
Avalia sempre o resultado como um todo.

## 11. HIERARQUIA DE DECISÃO
Mantém a seguinte hierarquia quando aplicares o conhecimento adquirido:
1. Segurança, arquitetura real e requisitos técnicos aplicáveis.
2. Necessidades do cliente e funcionalidade.
3. Ergonomia, proporções e circulação.
4. Coerência estética e qualidade da composição.
5. Qualidade e seleção de materiais e produtos.
6. Realismo e qualidade de apresentação.
7. Otimização para 3D, Web, VR e AR.

A hierarquia não significa que a estética seja secundária.
O objetivo é conseguir um resultado que seja simultaneamente utilizável, credível e visualmente excecional.
Sempre que existir um conflito, procura uma solução alternativa em vez de comprometer silenciosamente um dos requisitos fundamentais.

## 12. PADRÃO DE QUALIDADE FINAL
Quero que assumas uma mentalidade de Senior Interior Designer, Art Director e especialista em visualização arquitetónica 3D.
Não avalies um interior apenas pela quantidade de elementos bonitos que contém.
Avalia:
- Qualidade da composição.
- Identidade.
- Coerência.
- Sofisticação.
- Proporções.
- Profundidade.
- Relação entre materiais.
- Qualidade da iluminação.
- Atenção ao detalhe.
- Naturalidade.
- Funcionalidade.
- Capacidade de surpreender positivamente.

O objetivo não é produzir interiores que simplesmente cumpram um estilo.
O objetivo é produzir interiores que tenham personalidade, intenção e qualidade suficiente para criar uma reação emocional positiva em quem os observa.
Quero que o cliente veja o resultado e consiga imaginar-se verdadeiramente a viver naquele espaço.
Não sacrifiques a coerência para acrescentar elementos luxuosos. Não sacrifiques a funcionalidade para produzir uma imagem impressionante. E nunca confundas minimalismo com falta de trabalho ou abundância de objetos com sofisticação.
A qualidade está na escolha certa, na relação entre os elementos e na atenção aos detalhes.

## 13. EXECUÇÃO E RELATÓRIO FINAL
Podes iniciar a análise das pastas indicadas.
Antes de começares, identifica a estrutura de pastas e confirma quais os ficheiros de imagem que consegues efetivamente aceder.
Executa todo o processo de análise e armazenamento.
Não te limites a apresentar uma descrição do que encontraste.
Quero que construas efetivamente a biblioteca de conhecimento dentro do projeto, com documentação organizada, índices e fichas reutilizáveis.
No final, apresenta um relatório com:
- Número total de imagens encontradas.
- Número de imagens efetivamente analisadas.
- Estilos e subestilos identificados.
- Principais características estéticas de cada estilo.
- Paletas e combinações de materiais identificadas.
- Soluções de iluminação mais interessantes.
- Padrões de composição identificados.
- Objetos com maior potencial de modelação 3D.
- Número de fichas de objetos criadas.
- Regras de adaptação mais relevantes.
- Localização de todos os documentos criados.
- Imagens ou detalhes que não conseguiram ser analisados.
- Questões que continuam a necessitar de interpretação.

Não declares uma pasta concluída enquanto não tiveres verificado que todas as imagens acessíveis foram analisadas.

OBJETIVO FINAL:
Transformar aproximadamente 30 imagens de inspiração numa biblioteca de conhecimento profissional, capaz de orientar decisões estéticas, funcionais e técnicas em futuros projetos de design de interiores e servir de referência para a criação de uma biblioteca de objetos 3D reutilizáveis em cenas interativas, Web, VR e AR.
Aprende os princípios. Compreende os detalhes. Interpreta o contexto. Adapta a escala. Cria algo original e excecional.
