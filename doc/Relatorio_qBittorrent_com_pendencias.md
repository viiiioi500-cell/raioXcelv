Raio-X de um projeto open source: qBittorrent 5.3.1

Instituto Federal do Piauí – Campus Picos
Tecnologia em Análise e Desenvolvimento de Sistemas
Engenharia de Software III – Trabalho Prático – Prof. Anthony

**Integrantes: Victhor, Cersa, Luan e Ezequias (grupo de quatro, autorizado pelo professor)**

**Versão analisada:** tag release-5.3.1, commit f3cfbccd42dc07e7aa174b525f6d6dfd2d0595a0

**Repositório do grupo:** https://github.com/viiiioi500-cell/raioXcelv.git

# Resumo

**Este trabalho mede a qualidade do código e dos testes do qBittorrent 5.3.1, um cliente BitTorrent livre escrito em C++ com Qt. O grupo compilou o projeto, executou a suíte, classificou os 23 arquivos de teste em uma pirâmide, mediu cobertura com gcov, calculou LCOM, CBO e complexidade ciclomática em nove classes e leu 20 métodos de teste com os critérios FIRST. A suíte tem 19 arquivos de unidade, 4 de integração e nenhum de sistema, e cobre 1,39% das linhas e 0,80% dos branches de src/ sem 3rdparty. As classes de maior complexidade, TransferListModel e TorrentsController, não têm teste. A suíte reprovava um teste por depender do locale do sistema; a injeção do locale por parâmetro levou a suíte de 22/23 para 23/23. Por fim, 21 casos novos para userFriendlyDuration levaram a função de 0% para 100% de linhas e de 0% para 69,05% de branches. Nenhum número foi estimado a olho: todos vêm de ferramenta ou de script reproduzível.**

# Sumário

**1. Introdução**

**2. Etapa 0 — Escolha e justificativa do projeto**

**3. Etapa 1 — Ambiente, build e execução da suíte**

**4. Etapa 2 — Pirâmide de testes**

**5. Etapa 3 — Cobertura de testes**

**6. Etapa 4 — Métricas de software**

**7. Etapa 5 — Leitura qualitativa dos testes**

**8. Etapa 6 — Melhoria de testabilidade**

**9. Etapa 7 — Novos testes**

**10. Síntese cruzada**

**11. Histórico Git e autoria**

**12. Dificuldades encontradas e soluções**

**13. Conclusão**

**14. Referências e evidências**

**Apêndice A — Análise individual dos 20 métodos de teste**

**Apêndice B — Como reproduzir**

# 1. Introdução

## 1.1. Objetivo

O objetivo do trabalho é medir a qualidade do qBittorrent com dados verificáveis. Para isso, o grupo compilou o projeto, executou a suíte de testes, classificou os testes em uma pirâmide, mediu cobertura, calculou métricas de software, leu a qualidade dos testes existentes, propôs uma melhoria de testabilidade e escreveu testes novos.

O trabalho **não** avalia o produto pelo uso. Ele avalia o **código e os testes**. Nenhum número foi estimado “a olho”: todos vêm de ferramenta ou de contagem reproduzível por script.

## 1.2. Perguntas que o trabalho responde

1.  O projeto é adequado para análise de testes? (Etapa 0)
2.  O projeto compila e a suíte passa neste ambiente? (Etapa 1)
3.  Que tipos de teste existem e em que proporção? (Etapa 2)
4.  Quanto do código a suíte executa? (Etapa 3)
5.  Como o código se comporta em coesão, acoplamento e complexidade? (Etapa 4)
6.  Os testes existentes são bons? (Etapa 5)
7.  O código é fácil de testar? O que pode melhorar? (Etapa 6)
8.  É possível contribuir com testes novos e medir o ganho? (Etapa 7)

## 1.3. Resumo dos resultados

h>

| Etapa | Resultado principal |
| --- | --- |
| 0 — Escolha | qBittorrent 5.3.1, GPLv2+/GPLv3+, 607 arquivos e 133.312 linhas em src/ |
| 1 — Build e testes | 22/23 na primeira execução; **23/23** depois da correção da Etapa 6 |
| 2 — Pirâmide | **19 unidade, 4 integração, 0 sistema**, 23 arquivos |
| 3 — Cobertura | C0 **1,39%** (742/53.393); C1 **0,80%** (686/86.029); 599 de 634 arquivos sem execução |
| 4 — Métricas | 9 classes; **611 métodos**; soma V(G) **1.563**; média 2,56; máximo 66 |
| 5 — Qualitativa | 20 métodos, 231 asserções de runtime, 15 static_assert, 1 falha de repetibilidade |
| 6 — Testabilidade | locale injetado por parâmetro; suíte de 22/23 para **23/23** |
| 7 — Novos testes | 21 casos; **0/25 → 25/25** linhas; **0/42 → 29/42** branches |

A leitura em uma frase: a suíte é pequena, rápida e correta no que cobre, mas cobre **cerca de 1,4%** do código de produção, e as camadas mais usadas pelo usuário (GUI, WebUI, sessão BitTorrent) não têm teste automatizado.

## 1.4. Organização do documento

As seções 2 a 9 seguem as etapas 0 a 7, na ordem do trabalho. A seção 10 cruza os resultados entre etapas. As seções 11 a 13 tratam de histórico Git, dificuldades e conclusão. A seção 14 traz referências e evidências. O Apêndice A detalha os 20 métodos de teste lidos; o Apêndice B explica como reproduzir as medições.

# 2. Etapa 0 — Escolha e justificativa do projeto

## 2.1. O que é o qBittorrent

O qBittorrent é um cliente do protocolo BitTorrent escrito em C++ com a biblioteca gráfica Qt. O próprio README descreve o programa como “a BitTorrent client programmed in C++ / Qt that uses libtorrent”.

O BitTorrent é um protocolo de distribuição de arquivos em rede ponto a ponto. O arquivo é dividido em pedaços, e cada participante baixa pedaços de vários outros participantes ao mesmo tempo, enquanto envia o que já tem. O programa resolve o problema de transportar arquivos grandes sem depender de um servidor central: ele lê arquivos .torrent ou links magnéticos, conecta-se a rastreadores e a outros pares, negocia os pedaços disponíveis, controla a largura de banda, retoma downloads interrompidos e verifica a integridade dos dados por hash.

Além do cliente de desktop, o projeto tem uma interface web (WebUI) e uma API HTTP, de modo que o mesmo núcleo pode ser controlado remotamente.

## 2.2. Finalidade e usuários

A finalidade declarada no README é “to be a good alternative to all other BitTorrent clients out there”, com ênfase em ser rápido, estável e com suporte a Unicode. O projeto não é comercial: é mantido por voluntários.

h>

| Perfil | Como usa o programa |
| --- | --- |
| Usuário final de desktop | Baixa e compartilha arquivos pela interface gráfica, em Windows, Linux ou macOS |
| Usuário avançado ou administrador | Usa a WebUI e a API para controlar o cliente em um servidor, sem abrir a interface |
| Desenvolvedor ou integrador | Usa a API HTTP e o motor de plugins em Lua para automatizar tarefas |

## 2.3. Por que o projeto é relevante para estudo

Quatro motivos objetivos, todos verificáveis no repositório:

1.  **Código real e de uso massivo.** É um dos clientes BitTorrent livres mais usados. A release 5.3.1 tem instaladores oficiais para Windows, AppImages para Linux e pacotes para macOS, todos assinados com PGP.
2.  **Processo de desenvolvimento organizado.** Há modelo de issue e de pull request, política de segurança (SECURITY.md), dependabot e integração contínua no GitHub Actions, com fluxos separados para Ubuntu, Windows, macOS, WebUI, Python e verificação de arquivos.
3.  **Preocupação com qualidade já declarada.** Há análise estática no Coverity, verificação com CodeQL e uma suíte de testes própria em test/, ativada pela opção de build TESTING.
4.  **Histórico e governança públicos.** O arquivo AUTHORS lista autor original, mantenedor atual e contribuidores, o que permite discutir manutenção e propriedade do código em sala de aula.

## 2.4. Licença

A licença está no arquivo COPYING, não em um arquivo chamado LICENSE. O texto oficial diz:

The qBittorrent source code is licensed under the GNU General Public License, version 2 or (at your option) any later version (GPLv2+). However, the binary distribution is licensed under GNU General Public License, version 3 or (at your option) any later version (GPLv3+), because it contains GPLv3+ assets (eg images).

Ou seja: **código-fonte em GPLv2 ou posterior** e **distribuição binária em GPLv3 ou posterior**, porque os binários incluem imagens e outros recursos sob GPLv3. O mesmo arquivo registra uma exceção que permite ligar o programa à biblioteca OpenSSL e distribuir o executável resultante.

Consequência prática: a GPL permite estudar, executar, modificar e redistribuir o código, desde que os trabalhos derivados mantenham a mesma licença e o código-fonte seja disponibilizado. Isso viabiliza a análise acadêmica e a produção dos patches das Etapas 6 e 7 sem violar a licença.

A versão foi confirmada no código: src/base/version.h.in define QBT_VERSION_MAJOR 5, QBT_VERSION_MINOR 3, QBT_VERSION_BUGFIX 1 e QBT_VERSION_BUILD 0, com QBT_VERSION_STATUS vazio (o comentário do arquivo diz “Should be empty for stable releases!”), o que gera a versão v5.3.1.

## 2.5. Por que o projeto é adequado para a análise

h>

| Característica | Como aparece no projeto |
| --- | --- |
| Suíte existente e isolada | 23 programas em test/, 2.879 linhas, Qt Test, cada um registrado no CTest |
| Testes pequenos e homogêneos | QCOMPARE, QVERIFY e provedores _data, o que permite contar asserções e avaliar FIRST |
| Código acessível sem interface gráfica | As classes de src/base formam a biblioteca qbt_base; os testes usam QTEST_APPLESS_MAIN |
| Cobertura baixa e desigual | 1,39% de C0 e 0,80% de C1, com espaço claro para contribuição |
| Ferramentas disponíveis | CMake, Ninja, -DTESTING=ON, alvo check e gcov gerado pelo GCC sem configuração extra |
| Tamanho suficiente, mas não proibitivo | Massa para LCOM, CBO e V(G), com build de minutos em máquina comum |

## 2.6. O que consideramos um tamanho adequado

Antes de justificar a escolha pelo tamanho, o grupo define o critério. Para esta atividade, consideramos adequado um projeto que possua **quantidade suficiente de código de produção**, **diferentes módulos** e uma **suíte de testes automatizados** capaz de permitir análises de cobertura, complexidade e qualidade.

h>

| Critério | Por que importa | Como o qBittorrent atende |
| --- | --- | --- |
| Código de produção suficiente | Sem massa de código, cobertura e métricas viram exemplos de sala de aula | 607 arquivos .cpp/.h em src, com 133.312 linhas |
| Módulos diferentes | Permite comparar camadas (núcleo, interface, API) em vez de um bloco único | base, gui, webui, app e searchengine |
| Suíte automatizada | Permite medir cobertura, avaliar FIRST e propor melhorias | 23 arquivos de teste, 2.879 linhas, Qt Test e CTest |

O qBittorrent atende aos três critérios: possui 607 arquivos de produção, aproximadamente 133 mil linhas de código e 23 arquivos de testes. O tamanho é suficiente para as Etapas 2 a 7, mas não proibitivo: o build completo termina em minutos com paralelismo moderado. Um projeto menor não teria massa para medir; um projeto maior dificultaria a leitura e o build na máquina do grupo.

## 2.7. Tamanho, organização e tecnologias

**Tamanho (arquivos versionados):**

h>

| Conjunto | Quantidade | Linhas |
| --- | --- | --- |
| Arquivos .cpp e .h em src | 607 | 133.312 |
| Arquivos de teste em test | 23 | 2.879 |
| Interfaces .ui | 37 | — |
| Traduções .ts | 61 | — |

Subpastas de src: webui (567 arquivos, inclui HTML, CSS e JavaScript), icons (369), base (355), gui (281), lang (63), app (20) e searchengine (12).

**Organização.** O código é separado por responsabilidade: src/base concentra a lógica sem interface (utilitários, tipos, rede, armazenamento); src/gui tem a interface de desktop; src/webui tem a interface web e a API; src/app tem a inicialização; src/searchengine tem o motor de busca em Python; test/ tem a suíte. O build é descrito por CMake, com opções explícitas por plataforma e por recurso (GUI, WEBUI, PLUGINS, TESTING).

**Tecnologias.** C++20 (com concepts já usados nos testes), Qt 6.6 ou superior, libtorrent 1.2.19 ou 2.0.10 ou superior, Boost 1.76 ou superior, OpenSSL 3.0.2 ou superior, zlib 1.2.11 ou superior, CMake 3.16 ou superior e Python 3.13 ou superior para o motor de busca. Os testes usam Qt Test e CTest.

## 2.8. Limitações encontradas na escolha

1.  **A cópia local não tem histórico Git.** Há um único commit e nenhuma tag. A versão foi confirmada pelo código (src/base/version.h.in) e pela tag release-5.3.1 do repositório oficial.
2.  **A suíte é opcional e restrita.** Só compila com -DTESTING=ON, que vem desligado, e cobre apenas classes de src/base.
3.  **Não há cobertura na integração contínua.** O projeto usa Coverity e CodeQL, que fazem análise estática; a cobertura foi medida à parte, com gcov/gcovr.
4.  **Compilação Debug falha neste ambiente.** Com libtorrent 2.1.3, -O0 não linka (símbolo session_handle::global_peer_class_id indefinido).
5.  **Recursos limitados de máquina.** Com 5,8 GB de RAM, 16 tarefas esgotam a memória; foi preciso limitar a 3 tarefas.
6.  **Testes de GUI não imprimem no console.** No Windows, os executáveis são de subsistema gráfico e precisam de -o para gravar o resultado em arquivo.
7.  **Um teste depende do idioma do sistema.** testfriendlyUnitCompact falha em pt-BR; foi tratado na Etapa 6.
8.  **Contribuições não foram enviadas ao projeto. Os patches das Etapas 6 e 7 ficaram na branch do grupo e não foram enviados como pull request ao repositório oficial.**

# 3. Etapa 1 — Ambiente, build e execução da suíte

## 3.1. Ambiente

h>

| Item | Valor |
| --- | --- |
| Sistema operacional | Windows 11 |
| Toolchain | MSYS2 UCRT64 (C:\msys64\ucrt64) |
| Compilador | GCC/G++ 16.2.0 |
| CMake | 4.5.1 |
| Ninja | 1.13.2 |
| Qt | 6.12.1 |
| Boost | 1.92.0 |
| libtorrent-rasterbar | 2.1.3 |
| OpenSSL (detectado pelo CMake) | 4.1.1 |
| zlib | 1.4 |

## 3.2. Comandos usados

O caminho do projeto tem mais de 250 caracteres, o que estoura o limite de arquivos de objeto: o moc falha com Cannot create ... No such file or directory. Por isso o projeto é acessado por uma unidade virtual:

subst Q: "<pasta do projeto>"
cd /q
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo -DTESTING=ON \
-DCMAKE_PREFIX_PATH=C:/msys64/ucrt64
cmake --build build --parallel 3
cmake --build build --target check

## 3.3. Decisões de build e o motivo de cada uma

h>

| Decisão | Motivo |
| --- | --- |
| RelWithDebInfo | o build Debug (-O0) não linka com libtorrent 2.1.3; com otimização o símbolo é resolvido em tempo de compilação |
| --parallel 3 | a máquina tem 5,8 GB de RAM; com 16 jobs o cc1plus estoura a memória |
| subst Q: | o caminho tem mais de 250 caracteres e o moc falha |
| TESTING=ON | compila os 23 executáveis e registra os testes no CTest |

O configure confirma as opções GUI, WEBUI, PLUGINS, STACKTRACE e TESTING habilitadas. O build termina com EXIT_BUILD=0 e gera build/qbittorrent.exe e 23 executáveis em build/test/.

## 3.4. Primeira execução: 22 de 23

96% tests passed, 1 tests failed out of 23
Total Test time (real) = 3.08 sec

The following tests FAILED:
19 - testutilsmisc (Failed)

A falha era esta:

FAIL! : TestUtilsMisc::testfriendlyUnitCompact() Compared values are not the same
Actual (Utils::Misc::friendlyUnitCompact(1000)): "0,97 K"
Expected ((u"0.97" + QChar::Nbsp + u"K")) : "0.97 K"
Q:/test/testutilsmisc.cpp(46) : failure location

Causa: Utils::String::fromDouble() formata com QLocale::system() (src/base/utils/string.cpp:49), que nesta máquina usa vírgula como separador decimal. O teste fixa o valor com ponto. Não é defeito de compilação nem de lógica do produto: é um teste sensível ao locale da máquina. LC_ALL=C não altera o resultado, porque no Windows o Qt usa o locale do sistema.

## 3.5. Problema do CTest e como foi resolvido

O build foi configurado com a unidade virtual Q:. Os arquivos do CMake guardam esse prefixo:

# build/test/CTestTestfile.cmake
add_test(testutilsmisc "Q:/build/test/testutilsmisc.exe")

Quando a máquina reinicia, o subst desaparece. Sem Q:, o CTest não encontra os executáveis e marca os 23 testes como Not Run; o Ninja também pode parar com mkdir(Q:): No such file or directory.

A correção é de ambiente, sem alterar código:

/c/Windows/System32/subst.exe Q: "<pasta do projeto>"
subst # confere o mapeamento
ls /q/build/test/testutilsmisc.exe

No Git Bash desta máquina, subst não está no PATH; é preciso chamar o executável pelo caminho completo.

## 3.6. Execução final: 23 de 23

Depois da correção da Etapa 6, a suíte foi executada de novo no build instrumentado:

100% tests passed out of 23
Total Test time (real) = 2.27 sec

h>

| Medida | Valor |
| --- | --- |
| Testes registrados | 23 |
| Aprovados | **23** |
| Reprovados | **0** |
| Tempo (log registrado) | 2,27 s |
| Tempo (execução anterior, mesma build) | 11,40 s |

A diferença de tempo vem do cache de disco do Windows; o resultado é o mesmo. Log: evidencias/ctest-final-23de23.txt.

O build usado é o build-cov/, instrumentado com --coverage, que contém a refatoração da Etapa 6 e os testes da Etapa 7. O build/ simples tem executáveis de 03/12, anteriores à correção do locale, e por isso reprovava testutilsmisc.

## 3.7. Limitações

-   O subst é temporário: depois de reiniciar, o CTest volta a falhar até o mapeamento ser recriado. A solução definitiva é reconfigurar o build em um caminho curto e sem acento (por exemplo C:\qbt), o que exige recompilar.
-   O build simples (build/) não foi reconstruído por completo; a evidência de 23/23 vem do build instrumentado, com o mesmo código-fonte.
-   Não há teste de sistema: os 23 arquivos são de unidade ou de integração.

# 4. Etapa 2 — Pirâmide de testes

## 4.1. Como as três categorias foram definidas

**Teste de unidade.** Verifica uma única unidade de código (função, método, classe de valor, container) de forma isolada. Os sinais típicos são: entradas e saídas montadas em memória, sem disco, rede ou GUI; chamada direta à unidade; e execução em milissegundos. Não é o nome do arquivo nem o uso de QCOMPARE que define a categoria, e sim o comportamento exercitado.

**Teste de integração.** Verifica se dois ou mais componentes funcionam juntos, inclusive um componente do projeto com uma biblioteca externa. Usa componentes reais e verifica o contrato na fronteira, mas não executa um fluxo completo do aplicativo.

**Teste de sistema.** Verifica uma funcionalidade completa, de ponta a ponta, com a infraestrutura real: GUI, WebUI/API, sessão, arquivos e rede. Sobe a aplicação (ou parte dela com o mesmo ciclo de vida) e valida um caso de uso.

Para cada teste, o grupo respondeu a cinco perguntas: verifica uma única unidade? usa componentes reais? depende de comunicação entre módulos? executa um fluxo completo? usa dublês para isolar dependências?

## 4.2. Estrutura da suíte

-   test/CMakeLists.txt declara set(testFiles ...) com 23 nomes e, para cada um, cria um executável (add_executable), registra no CTest (add_test) e adiciona ao alvo check.
-   test/Readme.md explica como ativar a suíte: -DTESTING=ON e cmake --build <build> --target check.
-   Cada arquivo tem uma classe de teste e um QTEST_APPLESS_MAIN.
-   Os dados de apoio ficam em test/testdata/: size10.txt (10 bytes) e crlf.txt, usados só pelo teste de I/O.
-   Total de 67 slots na época da Etapa 2: 62 nos 19 arquivos de unidade e 5 nos 4 de integração, contando initTestCase, cleanupTestCase e provedores _data. Hoje são 70, porque a Etapa 6 acrescentou 1 e a Etapa 7 acrescentou 2. Os 23 arquivos não mudaram.

## 4.3. Representação visual

[Image: Pirâmide de testes do qBittorrent 5.3.1]

**Figura 1 —** 19 arquivos de unidade, 4 de integração e nenhum de sistema. A base concentra quase toda a suíte.

h>

| Nível | Arquivos | Slots (na Etapa 2) |
| --- | --- | --- |
| Unidade | **19** | 62 |
| Integração | **4** | 5 |
| Sistema | **0** | 0 |
| **Total** | **23** | **67** |

## 4.4. Inventário dos 23 arquivos

h>

| Arquivo | Classe de teste | Componente testado |
| --- | --- | --- |
| testalgorithm.cpp | TestAlgorithm | src/base/algorithm.h (HasMappedType, removeIf, sorted) |
| testbittorrentpeeraddress.cpp | TestBittorrentPeerAddress | src/base/bittorrent/peeraddress.{h,cpp} |
| testbittorrenttorrentdescriptor.cpp | TestBittorrentTorrentDescriptor | torrentdescriptor.cpp (parse) + libtorrent |
| testbittorrenttrackerentry.cpp | TestBittorrentTrackerEntry | trackerentry.cpp (parseTrackerEntries) |
| testconceptsexplicitlyconvertibleto.cpp | TestExplicitlyConvertibleTo | concepts/explicitlyconvertibleto.h |
| testconceptsstringable.cpp | TestConceptsStringable | concepts/stringable.h |
| testglobal.cpp | TestGlobal | src/base/global.h (asConst) |
| testhttprequestparser.cpp | TestHttpRequestParser | http/requestparser.cpp (parse) |
| testorderedset.cpp | TestOrderedSet | src/base/orderedset.h |
| testpath.cpp | TestPath | src/base/path.{h,cpp} |
| testutilsbytearray.cpp | TestUtilsByteArray | utils/bytearray.h |
| testutilscompare.cpp | TestUtilsCompare | utils/compare.h (implementação própria) |
| testutilsdatetime.cpp | TestUtilsDateTime | utils/datetime.h |
| testutilsdict.cpp | TestUtilsDict | utils/dict.h |
| testutilsfs.cpp | TestUtilsFs | utils/fs.h (toValidFileName) |
| testutilsgzip.cpp | TestUtilsGzip | utils/gzip.cpp + zlib |
| testutilshashvalue.cpp | TestUtilsHashValue | utils/hashvalue.h + Boost.Unordered |
| testutilsio.cpp | TestUtilsIO | utils/io.cpp (readFile) + sistema de arquivos |
| testutilsmisc.cpp | TestUtilsMisc | utils/misc.cpp (friendlyUnitCompact) |
| testutilsnet.cpp | TestUtilsNet | utils/net.cpp (lessThan, isIPInSubnets, resolveForwardedClientAddress) |
| testutilsnumber.cpp | TestUtilsNumber | utils/number.h (clampingAdd) |
| testutilsstring.cpp | TestUtilsString | utils/string.h (joinIntoString, splitCommand) |
| testutilsversion.cpp | TestUtilsVersion | utils/version.h (Version<>) |

## 4.5. Classificação e justificativa

**Unidade (19).** Todos chamam um componente com dados em memória, sem disco, rede, GUI ou servidor:

-   testalgorithm.cpp: removeIf percorre QMap/QHash, sorted ordena QStringList e HasMappedType é static_assert.
-   testbittorrenttrackerentry.cpp: parseTrackerEntries só divide e apara QStringView e calcula tiers; não há I/O.
-   testconceptsexplicitlyconvertibleto.cpp e testconceptsstringable.cpp: provam conceitos só na compilação.
-   testglobal.cpp: asConst é utilitário de tipo.
-   testhttprequestparser.cpp: o parser recebe um QByteArray cru e devolve Request; não há servidor nem socket. Reutiliza splitToViews e unquote, mas o objeto sob teste é único.
-   testorderedset.cpp: exercita a API do container comparando a ordem.
-   testpath.cpp: testa a classe de valor Path; as diferenças de plataforma são só #ifdef Q_OS_WIN.
-   testutilsbytearray.cpp: utilitários puros de QByteArray, com tokenize como referência.
-   testutilscompare.cpp: usa a implementação própria de comparação natural. A dependência de QLocale::setDefault(English) é estado global da Qt, não um segundo componente do projeto.
-   testutilsdatetime.cpp, testutilsfs.cpp, testutilsnumber.cpp e testutilsstring.cpp: uma ou poucas funções puras.
-   testutilsdict.cpp: conceito e duas operações em QHash/QMap.
-   testutilsmisc.cpp: uma função e 11 entradas. É o teste que falhou por depender do locale do sistema: um teste de unidade sensível a estado global.
-   testutilsnet.cpp: opera só sobre QHostAddress em memória; não abre socket nem resolve DNS.
-   testutilsversion.cpp: Version<> inteiro em memória.

**Integração (4).**

h>

| Arquivo | Fronteira | Evidência no teste |
| --- | --- | --- |
| testbittorrenttorrentdescriptor.cpp | qBittorrent ↔ libtorrent | compara nativeParams.trackers e tracker_tiers do lt::add_torrent_params real |
| testutilsgzip.cpp | componente ↔ zlib | compressão e descompressão reais (deflateInit2, inflateInit2) e round-trip |
| testutilsio.cpp | componente ↔ sistema de arquivos | QFile/QSaveFile reais, testdata/*, /dev/null e /dev/zero |
| testutilshashvalue.cpp | componente ↔ Boost.Unordered | insere QString em boost::unordered_set real e confere o conjunto |

Nenhum deles executa um fluxo do aplicativo: não há sessão ativa, torrent baixando nem WebUI no ar.

**Sistema (0).** A afirmação correta é: **não foram identificados testes de sistema automatizados** na versão release-5.3.1. As evidências são:

1.  Todos os 23 executáveis usam QTEST_APPLESS_MAIN, que não cria nenhum objeto de aplicação. Quem cria um QCoreApplication é QTEST_GUILESS_MAIN; QTEST_MAIN cria um QApplication. Sem objeto de aplicação, não há GUI nem laço de eventos.
2.  Nenhum teste executa um caso de uso completo. O mais próximo termina na conversão de magnet para add_torrent_params.
3.  A busca por macros de teste em todo o repositório retorna apenas os 23 arquivos de test/; não há testes em gui, webui ou app.
4.  A suíte roda em cerca de 3 segundos, tempo incompatível com testes de sistema.

O limite da conclusão: a análise cobre o repositório na tag analisada. Testes manuais e roteiros de aceitação executados por mantenedores não podem ser vistos por inspeção de arquivos.

## 4.6. Arquivos com métodos de mais de um nível

Dois arquivos misturam níveis, e a escolha precisa ser declarada:

-   testbittorrentpeeraddress.cpp: testParse, testToString e testOperatorEquality são unidade; testOperatorLessThan delega a Utils::Net::lessThan e é integração no nível do método. O arquivo foi contado como **unidade**, com o método anotado.
-   testutilshashvalue.cpp: a comparação de hashes é unidade; o bloco com boost::unordered_set é integração. O arquivo foi contado como **integração**, porque é esse bloco que dá sentido a ele.

testhttprequestparser.cpp fica na fronteira, mas foi mantido como unidade: o segundo componente citado (Utils::String, Utils::ByteArray) é chamado pelo próprio código sob teste e não é preparado nem verificado pelo teste.

A regra adotada foi: **classificar o arquivo pelo nível mais alto que ele alcança e registrar o nível de cada método**. Consequência: a contagem por arquivo não é igual à contagem por caso, e a soma 19 + 4 + 0 = 23 fecha.

# 5. Etapa 3 — Cobertura de testes

## 5.1. Ferramenta e método

h>

| Item | Valor |
| --- | --- |
| Compilador | GCC/g++ 16.2.0 (MSYS2 UCRT64) |
| Instrumentação | --coverage (equivalente a -fprofile-arcs -ftest-coverage) |
| Extração | gcov 16.2.0 com --json-format --stdout -b -c |
| Agregação | cobertura/agregar-cobertura.py (script próprio, regras equivalentes ao gcovr) |
| HTML | gcovr 8.9 (--html-details), por diretório |

O script reproduz as regras do gcovr: C0 = linhas executadas ÷ total; C1 = branches tomados ÷ total, com variante “sem branches throw”; deduplicação por (arquivo, linha) e (arquivo, linha, índice do branch); separação de src/base/3rdparty; e processamento dos objetos dos testes, que executam cabeçalhos de src/base.

Os totais não vêm do gcovr porque ele falha na árvore inteira neste ambiente e soma instâncias de cabeçalhos (a página de string.h reporta 281 “linhas executáveis” para um arquivo de 126 linhas). O HTML do gcovr serve para navegação linha a linha. O método foi validado em um arquivo: o gcovr reproduziu exatamente 46/163 linhas e 43/240 branches de net.cpp, iguais aos do script.

## 5.2. Configuração da build instrumentada

cmake -B Q:/build-cov -G Ninja \
-DCMAKE_BUILD_TYPE=RelWithDebInfo \
-DTESTING=ON \
-DCMAKE_PREFIX_PATH=C:/msys64/ucrt64 \
-DCMAKE_CXX_FLAGS="--coverage" \
-DCMAKE_EXE_LINKER_FLAGS="--coverage" \
-DCMAKE_SHARED_LINKER_FLAGS="--coverage" \
-DCMAKE_CXX_FLAGS_RELWITHDEBINFO="-O2 -g -DNDEBUG"

cmake --build Q:/build-cov --parallel 1

A build Debug não linka contra libtorrent 2.1.3, como na Etapa 1, então a medição usa RelWithDebInfo. Consequência: -O2 inlina funções pequenas e altera a contagem de branches em cabeçalhos.

Os dados foram extraídos com os objetos e as fontes copiados para C:\qbcov, um caminho só com ASCII, porque o gcov não abre fonte com “Á” no caminho.

## 5.3. Escopo e valores de C0 e C1

Escopo final: src/, **sem** src/base/3rdparty. Foram instrumentadas 316 unidades de tradução (293 de src/ e 23 de test/).

h>

| Conjunto | C0 | C1 | C1 sem throw |
| --- | --- | --- | --- |
| src/ completo (inclui 3rdparty) | 783/55.350 = 1,41% | 706/88.383 = 0,80% | 706/58.378 = 1,21% |
| **src/ sem 3rdparty** | **742/53.393 = 1,39%** | **686/86.029 = 0,80%** | 686/56.559 = 1,21% |
| src/base/3rdparty (separado) | 41/1.957 = 2,10% | 20/2.354 = 0,85% | — |
| Somente src/base (alcançável) | 742/19.658 = 3,77% | 686/29.127 = 2,36% | — |

Nota de contagem. Os valores acima são os da tag release-5.3.1. A árvore de trabalho do grupo soma 14 linhas em src/ (Etapa 6) e 57 linhas em test/ (Etapas 6 e 7); por isso, uma contagem feita hoje, sem reverter os patches, dá 133.326 e 2.936. Os 23 arquivos de teste não mudam. A contagem foi refeita com git ls-files e wc -l.

[Image: Cobertura C0, C1 e C1 sem throw]

**Figura 2 —** C0 = 1,39% e C1 = 0,80% no escopo de 634 arquivos. O eixo vertical vai até 5% para que as barras fiquem visíveis; a escala está indicada.

h>

| Contagem de arquivos | Valor |
| --- | --- |
| Arquivos/cabeçalhos com dados de cobertura | 651 |
| Arquivos sem nenhuma linha executada (geral) | 615 |
| Arquivos com alguma execução (geral) | 36 |
| Arquivos sem 3rdparty | **634** |
| Sem 3rdparty: sem execução | **599** |
| Sem 3rdparty: com execução | **35** |
| Unidades de tradução instrumentadas | 316 (293 + 23) |

O valor 1,41% existe, mas é o escopo **com** 3rdparty; o número final do trabalho é 1,39%.

Por que 634 arquivos e não 537. A tag tem 537 arquivos .cpp e .h em src/ fora de src/base/3rdparty. Os dados de cobertura têm 634 arquivos fora do 3rdparty, por dois motivos: 425 são arquivos versionados que aparecem nos dados; 209 são artefatos gerados na build e gravados sob src/ — ui_*.h criados pelo uic e moc_*.cpp/*_autogen criados pelo moc. Os 112 arquivos versionados que faltam não aparecem nos dados porque não foram compilados nas 316 unidades de tradução medidas. O denominador de C0 e C1 é de linhas executáveis, não de arquivos; a contagem de arquivos serve só para mostrar a concentração.

## 5.4. Cobertura por diretório

h>

| Diretório | Arquivos | C0 | C1 |
| --- | --- | --- | --- |
| src/base/utils | 28 | **31,02%** (375/1.209) | **15,26%** (301/1.972) |
| src/base/http | 15 | **13,37%** (94/703) | **8,33%** (86/1.033) |
| src/base (raiz) | 39 | 6,62% (156/2.356) | 4,64% (179/3.857) |
| src/base/bittorrent | 65 | 1,40% (116/8.278) | 0,93% (118/12.635) |
| src/base/rss | 15 | 0,05% (1/2.095) | 0,07% (2/2.887) |
| src/base/net | 19 | 0% (0/1.558) | 0% (0/2.855) |
| src/base/plugins | 7 | 0% (0/664) | 0% (0/1.112) |
| src/base/search | 6 | 0% (0/557) | 0% (0/1.214) |
| src/webui | 10 | 0% (0/1.029) | 0% (0/1.966) |
| src/webui/api | 22 | 0% (0/3.779) | 0% (0/11.071) |
| src/app | 13 | 0% (0/1.638) | 0% (0/2.677) |
| src/gui | 146 | 0% (0/16.805) | 0% (0/26.561) |

[Image: Cobertura por diretório]

**Figura 3 —** a cobertura se concentra em src/base/utils; GUI, WebUI e app ficam em 0%.

src/base/utils e src/base/http somam 469 das 742 linhas executadas (63,2%) em apenas 43 arquivos. A distribuição tem forma de ilha.

## 5.5. Arquivos-chave

h>

| Arquivo | C0 | C1 |
| --- | --- | --- |
| src/base/utils/hashvalue.h | 100,00% (4/4) | 50,00% (1/2) |
| src/base/utils/bytearray.cpp | 96,36% (53/55) | 81,03% (47/58) |
| src/base/orderedset.h | 90,00% (18/20) | 41,67% (35/84) |
| src/base/utils/gzip.cpp | 83,05% (49/59) | 43,75% (21/48) |
| src/base/utils/string.cpp | 57,45% (27/47) | 64,71% (22/34) |
| src/base/path.cpp | 55,51% (126/227) | 39,47% (105/266) |
| src/base/utils/string.h | 53,12% (17/32) | 32,50% (13/40) |
| src/base/http/requestparser.cpp | 51,98% (92/177) | 24,71% (86/348) |
| src/base/bittorrent/torrentdescriptor.cpp | 42,96% (61/142) | 26,21% (54/206) |
| src/base/utils/compare.h | 30,77% (4/13) | 0,00% (0/54) |
| src/base/utils/net.cpp | 28,22% (46/163) | 17,92% (43/240) |
| src/base/utils/io.cpp | 26,19% (22/84) | 12,37% (24/194) |
| src/base/utils/fs.cpp | 21,95% (36/164) | 11,62% (43/370) |
| src/base/utils/misc.cpp | 10,82% (21/194) | 4,01% (11/274) |

Arquivos pequenos com C0 = 100%: algorithm.h (8/8), bytearray.h (7/7), datetime.cpp (2/2), compare.cpp (32/32), dict.h (12/12), hashvalue.h (4/4) e number.cpp (7/7). Em vários deles o C1 é baixo (number.cpp 0%, hashvalue.h 50%), o que mostra que poucas linhas podem esconder muitas decisões não tomadas.

**Sem nenhuma execução (maiores em linhas):**

h>

| Arquivo | Linhas | C0 |
| --- | --- | --- |
| src/base/bittorrent/sessionimpl.cpp | 3.800 | 0% |
| src/gui/ui_optionsdialog.h (gerado pelo uic) | 2.179 | 0% |
| src/base/bittorrent/torrentimpl.cpp | 1.617 | 0% |
| src/webui/api/torrentscontroller.cpp | 1.460 | 0% |
| src/gui/optionsdialog.cpp | 1.391 | 0% |
| src/gui/mainwindow.cpp | 1.118 | 0% |
| src/base/preferences.cpp | 844 | 0% |

## 5.6. Por que a cobertura geral é baixa

1.  **A suíte testa só src/base.** Nenhum teste inicia a aplicação, a GUI, a WebUI ou uma sessão BitTorrent real.
2.  **O código de maior volume está nas camadas não testadas.** src/gui tem 16.805 linhas, 31,5% do total medido, e nenhuma é executada. Somando webui, webui/api e app, chegam a 23.251 linhas, 43,5% do denominador.
3.  **O núcleo de domínio exige ambiente real.** sessionimpl.cpp e torrentimpl.cpp só rodam com uma sessão libtorrent ativa.
4.  **O denominador inclui código gerado.** São 172 arquivos *_autogen* e de uic (5.719 linhas, 10,7% do total), todos com 0%.

## 5.7. C0 e C1: o que cada um mede

A **cobertura de linhas (C0)** conta quantas linhas executáveis rodaram pelo menos uma vez. A **cobertura de branches ou decisões (C1)** conta quantos resultados de cada decisão foram tomados; cada if, while, for, switch, && e || gera dois ou mais caminhos.

Um exemplo do próprio trabalho: requestparser.cpp tem 51,98% de C0 e 24,71% de C1. O teste executa metade das linhas, mas só um quarto das decisões, porque usa entradas válidas e poucas de erro. O pior caso é number.cpp: 100% de C0 e 0% de C1.

## 5.8. Limitações da medição

1.  **Configuração -O2**, porque Debug não linka com libtorrent 2.1.3.
2.  **Totais de script próprio**, não do gcovr, que falha na árvore inteira e infla cabeçalhos.
3.  **Código gerado no denominador**: 172 arquivos e 5.719 linhas.
4.  **Um teste falhou na coleta**: testutilsmisc, pelo locale pt-BR. A falha não invalida os dados, mas a suíte não estava 100% verde na medição.
5.  **Medição única**, sem repetição para avaliar variação.
6.  **Cobertura não é qualidade**: 1,39% não significa “1,39% correto”.
7.  **O número depende do denominador**; por isso o escopo é sempre declarado.
8.  **Os valores são anteriores à Etapa 7**: misc.cpp aparece com 10,82% e chega a 23,98% depois dos testes novos.

C0 e C1 não significam que o software está “1,39% correto”. Significam que a suíte executa uma fração pequena e concentrada do código.

# 6. Etapa 4 — Métricas de software

## 6.1. Amostra e critério de seleção

O guia pede uma amostra representativa de classes de produção, cobrindo quatro frentes:

h>

| Frente | Classes escolhidas |
| --- | --- |
| Gerenciamento de torrents | BitTorrent::TorrentDescriptor, BitTorrent::TorrentInfo |
| Gerenciamento de configurações | Preferences, SettingsStorage, Application |
| Interface | TransferListModel, MainWindow |
| Comunicação/integração | TorrentsController (WebAPI), Net::DownloadManager |

Critério usado, e não “escolher as fáceis”:

1.  as classes existem nesta versão e são usadas nos fluxos principais;
2.  há classes pequenas e grandes (de 90 a 2.562 linhas de .cpp), incluindo classes de estado, fachadas, modelos Qt e “god classes” de UI;
3.  há classes com alta e baixa expectativa de coesão e acoplamento, para que a interpretação compare casos;
4.  a amostra inclui classes exercitadas e não exercitadas pela suíte, o que permite cruzar métricas com cobertura.

h>

| Classe | Cabeçalho / fonte (linhas) |
| --- | --- |
| BitTorrent::TorrentDescriptor | torrentdescriptor.h 90 / .cpp 344 |
| BitTorrent::TorrentInfo | torrentinfo.h 102 / .cpp 330 |
| Preferences | preferences.h 464 / .cpp 2.222 |
| SettingsStorage | settingsstorage.h 130 / .cpp 243 |
| Application | application.h 236 / .cpp 1.542 |
| TransferListModel | transferlistmodel.h 165 / .cpp 814 |
| MainWindow | mainwindow.h 281 / mainwindow.cpp 2.138 |
| TorrentsController | torrentscontroller.h 134 / .cpp 2.562 |
| Net::DownloadManager | downloadmanager.h 188 / .cpp 431 |

## 6.2. Definições adotadas

**LCOM (definição do livro-texto da disciplina: Chidamber & Kemerer, 1991, na forma simplificada). Para uma classe com m métodos e a atributos, seja Ai o conjunto de atributos usados pelo método i:**

-   P = número de pares de métodos com Ai ∩ Aj = ∅;
-   LCOM = P, isto é, o número de pares de métodos que não usam nenhum atributo em comum;
-   Q = número de pares com Ai ∩ Aj ≠ ∅, mostrado só para leitura.

Quanto maior P, menos coesa é a classe. Convenções aplicadas e declaradas:

-   métodos static ficam fora (não acessam estado de instância);
-   construtores, destrutor, operator= e métodos = default/= delete ficam fora; o número deles é registrado;
-   getters e setters de um único atributo ficam fora, porque o livro os trata como acesso, não como comportamento; a quantidade excluída aparece em cada classe;
-   sobrecargas foram contadas como um método (uso = união dos corpos);
-   método sem acesso a atributo conta como conjunto vazio, o que é o comportamento da fórmula e uma de suas críticas conhecidas.

**LCOM1 (variante de Chidamber & Kemerer de 1991) = max(0, P − Q). É mostrado como complemento: desconta os pares que compartilham atributo e pode zerar classes grandes. O script metricas/lcom_livro.py calcula a variante do livro; metricas/analisar_metricas.py calcula as duas.**

**LCOM2 (Chidamber & Kemerer, 1994) = 1 − (soma de μ(Aj)) / (m · a), onde μ(Aj) é o número de métodos que usam Aj; fica indefinido sem atributos.**

**LCOM4** (Hitz & Montazeri) = número de componentes conexos do grafo em que dois métodos são ligados se compartilham atributo ou se um chama o outro. O valor 1 indica classe coesa.

**CBO** (Coupling Between Objects) = número de classes distintas das quais a classe depende. Foram contadas dependências por: classe base, tipo de atributo, tipo de parâmetro e de retorno, tipo de variável local explícita e chamada qualificada Classe::metodo(...) ou new Classe. #include **não** conta. A tabela mostra duas colunas: CBO projeto (classes e aliases deste repositório) e CBO total (projeto + Qt/STL/libtorrent). O total é a métrica oficial.

**Complexidade ciclomática** (convenção da disciplina): , em que é o número de decisões: if (inclusive if constexpr) e cada else if; for e while (inclusive o de do/while); cada case de switch (default não conta); catch; e o operador ternário ?:. && e || **não** entram.

## 6.3. Ferramentas e validação

h>

| Ferramenta | Versão | Papel |
| --- | --- | --- |
| metricas/analisar_metricas.py | — | calcula LCOM (P, Q, LCOM1 e complementos), CBO e V(G) da disciplina |
| lizard | 1.26.1 | conferência independente da complexidade (CCN por função) |
| clang-tidy | não usado | não calcula V(G) |
| CppDepend | não usado | comercial, com definições próprias |

Não há ferramenta livre de LCOM/CBO para C++ (ck é só Java). Por isso o script implementa a fórmula da disciplina e a validação foi feita **à mão** em classes pequenas:

h>

| Verificação | À mão | Script | Situação |
| --- | --- | --- | --- |
| TorrentDescriptor: P e Q | 48 e 30 | 48 e 30 | confere |
| TorrentDescriptor: CBO projeto | 4 | 4 | confere |
| DownloadManager: CBO projeto | 6 | 6 | confere |
| TorrentDescriptor::parse: V(G) | 2 if → 3 | 3 | confere |
| SettingsStorage::readNativeSettings: V(G) | 6 | 6 | confere |
| SettingsStorage::writeNativeSettings: V(G) | 7 | 7 | confere |
| SettingsStorage::storeValue: V(G) | 5 | 5 | confere |

Exemplo de LCOM em TorrentDescriptor. Dos 13 métodos com corpo, 6 são acessores de um único atributo e ficam fora; restam m = 7 métodos de comportamento e a = 6 atributos. Todos os 21 pares (C(7,2)) compartilham ao menos um atributo: Q = 21 e P = 0; por isso o LCOM do livro é 0, e o LCOM1 também é 0.

## 6.4. LCOM — resultados

h>

| Classe | m | a | Acessores fora | P | **Q** | LCOM | LCOM1 | LCOM4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BitTorrent::TorrentDescriptor | 7 | 6 | 6 | 0 | **21** | 0 | 0 | 5 |
| BitTorrent::TorrentInfo | 19 | 2 | 2 | 75 | **96** | 75 | 0 | 1 |
| Preferences | 200 | 0 | 111 | 19900 | **0** | 19900 | 19900 | 160 |
| SettingsStorage | 10 | 5 | 0 | 19 | **26** | 19 | 0 | 1 |
| Application | 36 | 27 | 17 | 590 | **40** | 590 | 550 | 2 |
| TransferListModel | 17 | 15 | 0 | 117 | **19** | 117 | 98 | 3 |
| MainWindow | 91 | 42 | 6 | 3676 | **419** | 3676 | 3257 | 22 |
| TorrentsController | 67 | 4 | 0 | 2179 | **32** | 2179 | 2147 | 59 |
| Net::DownloadManager | 8 | 6 | 2 | 20 | **8** | 20 | 12 | 2 |

Notas. m é o número de métodos considerados pelo livro, sem acessores, construtores e operadores. Acessores fora registra quantos getters/setters de um único atributo foram excluídos. O LCOM4 é calculado sobre todos os métodos com corpo, inclusive acessores, para não perder os grupos de acesso. Métodos estáticos ou de construção, fora do LCOM: 3, 0, 3, 3, 0, 0, 0, 0 e 4. Métodos sem acesso a atributo, que contam com conjunto vazio: 0, 4, 200, 2, 11, 6, 23, 58 e 0. O LCOM2, calculado sobre todos os métodos, está em metricas/lcom.csv.

h>

| Classe | Atributos mais usados | Leitura |
| --- | --- | --- |
| TorrentDescriptor | m_ltAddTorrentParams 8, m_info 3, quatro metadados com 1 | dois núcleos + quatro getters independentes |
| TorrentInfo | m_nativeInfo 15, m_nativeIndexes 7 | cache em volta do objeto libtorrent |
| SettingsStorage | m_data 7, m_lock 6, m_dirty 3, m_timer 3 | um único estado protegido por lock |
| Application | m_fileLogger 7, m_desktopIntegration 5, m_window 5, m_addTorrentManager 4 | subsistemas, cada um com seu grupo de métodos |
| TransferListModel | m_torrents 6; ícones com 2; m_statusStrings 1 | lista de torrents + cache de ícones e cores |
| MainWindow | m_ui 24, m_tabs 9, m_transferListWidget 9, m_propertiesWidget 7 | janela delega às abas e aos widgets |
| TorrentsController | m_torrentSourceCache 7, m_torrentMetadataCache 7 | só um cache é estado; as 58 ações são independentes |
| DownloadManager | m_networkCookieJar 5, m_sequentialServices 3 | dois grupos: cookies e filas de serviços |

**Leitura.** As classes se dividem em três grupos:

-   **Coesa: TorrentDescriptor tem LCOM = 0 (P = 0 em 21 pares). Os 7 métodos de comportamento usam o mesmo estado; os 6 acessores ficam fora da conta.**
-   **Intermediárias: SettingsStorage (P = 19 de 45 pares, 42%), TorrentInfo (75 de 171, 44%), DownloadManager (20 de 28, 71%) e TransferListModel (117 de 136, 86%). Há um estado comum, mas também métodos que não o usam.**
-   **De baixa coesão: MainWindow (3.676 de 4.095 pares, 90%), Application (590 de 630, 94%), TorrentsController (2.179 de 2.211, 99%) e Preferences (19.900 de 19.900, 100%).**

Application tem 27 atributos de subsistemas distintos e 11 métodos sem atributo; o LCOM4 mostra dois blocos: inicialização/linha de comando e o restante. É o exemplo de que variantes diferentes dão leituras diferentes.

Preferences é um caso degenerado: zero atributos de instância e 200 métodos analisados que delegam a SettingsStorage. A fórmula devolve C(200,2) = 19.900 pares disjuntos, o que não significa 200 métodos incoerentes; o LCOM não se aplica a uma fachada sem estado. O LCOM4 = 160 mostra os grupos de delegação que existem de fato.

## 6.5. CBO — resultados

h>

| Classe | CBO projeto | CBO total |
| --- | --- | --- |
| BitTorrent::TorrentDescriptor | 4 | 12 |
| BitTorrent::TorrentInfo | 5 | 11 |
| Preferences | 7 | 20 |
| SettingsStorage | 3 | 13 |
| Application | 34 | 54 |
| TransferListModel | 6 | 18 |
| MainWindow | 35 | 69 |
| TorrentsController | 28 | 42 |
| Net::DownloadManager | 6 | 23 |

Dependências de projeto que mais explicam a arquitetura:

h>

| Classe | Dependências de projeto |
| --- | --- |
| TorrentDescriptor | InfoHash, Path, TorrentInfo, TrackerEntry |
| TorrentInfo | InfoHash, Path, PathList, PieceRange, SHA1Hash |
| SettingsStorage | Path, Profile, Status |
| Preferences | Days, Path, Profile, SMTPEncryptionType, Service, SettingsStorage, Subnet |
| DownloadManager | DownloadHandler, DownloadHandlerImpl, DownloadRequest, ProxyConfiguration, ProxyConfigurationManager, ServiceID |
| TransferListModel | HideZeroValuesMode, Preferences, Torrent, TorrentList, TorrentState, UIThemeManager |
| TorrentsController | 28 classes, entre elas APIController, AddTorrentParams, DownloadManager, InfoHash, Preferences, Session, Torrent, TorrentDescriptor, TorrentFilter, TorrentInfo, TrackerEntry |
| Application | 34 classes, entre elas AddTorrentManagerImpl, ApplicationInstanceManager, BaseApplication, DesktopIntegration, FileLogger, MainWindow, Preferences, Session, SettingsStorage, WebUI |
| MainWindow | 35 classes: diálogos, widgets e serviços (Session, DownloadManager, Preferences, PowerManagement, ProgramUpdater, PluginsEngine) |

Exemplos de dependências externas: QNetworkAccessManager, QNetworkReply, QNetworkCookie, QSettings, QAbstractListModel, QIcon, QColor, lt::add_torrent_params, torrent_info, file_index_t, QMainWindow, QAction, QMessageBox, QFileDialog e QTabWidget.

**Leitura.**

-   O acoplamento cresce com a “largura” da camada: MainWindow (35/69) e Application (34/54) orquestram todos os subsistemas; TorrentsController (28/42) acopla-se a quase todo o domínio para expor a API.
-   Domínio e persistência são pouco acoplados: TorrentDescriptor (4), TorrentInfo (5), SettingsStorage (3) e DownloadManager (6) dependem de poucas classes do projeto.
-   Nenhuma dependência vem de #include. MainWindow inclui dezenas de cabeçalhos, mas só conta as classes usadas em atributos, parâmetros, retornos ou variáveis locais.
-   CBO total > projeto sempre: as classes usam Qt e libtorrent. DownloadManager tem a maior proporção externa (23 contra 6), porque é uma camada de rede.

## 6.6. Complexidade ciclomática

h>

| Classe | Métodos | Total V(G) | Média | Máx. | Método mais complexo | Total lizard |
| --- | --- | --- | --- | --- | --- | --- |
| BitTorrent::TorrentDescriptor | 16 | 24 | 1,50 | 3 | trackers | 26 |
| BitTorrent::TorrentInfo | 21 | 54 | 2,57 | 6 | matchesInfoHash | 70 |
| Preferences | 314 | 477 | 1,52 | 3 | getWebUIAuthSubnetWhitelist | 485 |
| SettingsStorage | 13 | 38 | 2,92 | 7 | writeNativeSettings | 39 |
| Application | 52 | 162 | 3,12 | 26 | runExternalProgram | 192 |
| TransferListModel | 17 | 265 | 15,59 | 66 | headerData | 281 |
| MainWindow | 97 | 226 | 2,33 | 9 | closeEvent | 266 |
| TorrentsController | 67 | 286 | 4,27 | 28 | addAction | 303 |
| Net::DownloadManager | 14 | 31 | 2,21 | 11 | applyProxySettings | 39 |
| **Total** | **611** | **1.563** | **2,56** | 66 | — | 1.701 |

Distribuição dos 611 métodos: 264 com V(G)=1 (43,2%), 276 com V(G)=2–3 (45,2%), 58 com V(G)=4–9 (9,5%) e 13 com V(G) ≥ 10 (2,1%).

**Nota de correção. A linha Application,arguments,9,,74 foi removida do total V(G). Ela não é um método de Application: o script casou a chamada Application::arguments() em src/app/application.cpp:299. Com a remoção, o total é 611 métodos e 1.563 de soma (não 612 e 1.572). O total do lizard é 1.701, e não 1.627: a coluna lizard dessa linha já estava vazia, então a remoção não altera a soma da ferramenta; 1.627 era uma soma equivocada. Para Application, o lizard soma 192 nos 52 métodos com corpo, valor que confere com metricas/resumo_complexidade.csv.**

Métodos com V(G) ≥ 10:

h>

| Classe | Método | V(G) | lizard | Linhas |
| --- | --- | --- | --- | --- |
| TransferListModel | headerData | 66 | 66 | 91 |
| TransferListModel | displayValue | 64 | 78 | 207 |
| TransferListModel | internalValue | 43 | 43 | 83 |
| TransferListModel | data | 43 | 43 | 73 |
| TorrentsController | addAction | 28 | 31 | 215 |
| Application | runExternalProgram | 26 | 29 | 156 |
| TransferListModel | getIconByState | 20 | 20 | 39 |
| TorrentsController | infoAction | 20 | 22 | 97 |
| TorrentsController | editTrackerAction | 17 | 23 | 78 |
| Application | exec | 16 | 22 | 176 |
| TorrentsController | fetchMetadataAction | 13 | 15 | 87 |
| Net::DownloadManager | applyProxySettings | 11 | 11 | 36 |
| TorrentsController | downloadFileAction | 10 | 10 | 46 |

A lista completa dos 611 métodos, com o número de decisões por tipo, está em metricas/complexidade.csv.

**Leitura.**

-   TransferListModel é o hotspot: média 15,59 e dois métodos com 66 e 64 decisões (switch de até 37 colunas). O arquivo está com 0% de cobertura. Complexidade alta sem teste é a pior combinação possível.
-   TorrentsController tem média 4,27; 58 dos 67 métodos só delegam. Baixa coesão é esperada em um controlador de API, que também está em 0% de cobertura.
-   Classes de dados têm complexidade baixa: TorrentDescriptor (1,50), TorrentInfo (2,57), SettingsStorage (2,92) e Preferences (1,52).
-   Application::runExternalProgram (26) é o método mais complexo fora da UI: monta linha de comando por sistema operacional.
-   MainWindow tem média baixa (2,33) apesar do tamanho: a maior parte dos 97 métodos é slot de uma ação que delega.

## 6.7. Comparação com o lizard

O lizard foi rodado por arquivo e comparado método a método.

h>

| Medida | Disciplina (D + 1) | lizard (CCN) |
| --- | --- | --- |
| Soma | 1.563 | 1.701 (+138; +8,8%) |
| Média | 2,56 | 2,78 |
| Métodos com valor igual | 540 de 611 (88,4%) | — |
| Métodos com valor diferente | 71 (11,6%) | — |
| Maior diferença | — | +14 (displayValue) |

Por que os números diferem:

1.  **Operadores lógicos.** O lizard conta && e ||; a disciplina não. Em 41 dos 71 métodos diferentes, a diferença é exatamente o número de &&/||. Dos 138 de diferença, 100 vêm daí.
2.  **Lambdas e handlers.** O lizard separa cada lambda e cada catch como função própria; a disciplina conta as decisões dentro do método.
3.  **catch de function-try-block.** O lizard lista o catch como função separada, que não casa com o método.
4.  **Blocos sob #if.** As duas abordagens analisam o texto e contam trechos condicionais; nesse ponto elas concordam.

## 6.8. Limitações

-   O parser trabalha com expressões regulares, não com AST: variáveis auto não são tipadas (subcontagem de CBO) e sobrecargas foram unidas.
-   Por isso há dois números para CBO (só projeto e total).
-   A média geral é puxada por Preferences, com 314 dos 611 métodos.

# 7. Etapa 5 — Leitura qualitativa dos testes

## 7.1. Amostra e método

Foram lidos **20 métodos de teste em 18 arquivos**, com leitura do código de teste e do código sob teste. Critérios de escolha:

-   20 métodos (o máximo sugerido), cobrindo 18 arquivos e tipos diferentes de componente: algoritmos, domínio de torrents, conceitos, parser HTTP, containers, caminhos, bytes, comparação, dicionário, sistema de arquivos, compressão, I/O, formatação e rede;
-   mistura de unidade e integração, para não restringir a leitura a um tipo;
-   inclusão dos casos que exigem ressalva: o teste que falha no ambiente (testutilsmisc), o sensível a locale global (testutilscompare) e os que só validam na compilação (testconceptsexplicitlyconvertibleto, testconceptsstringable);
-   no máximo 2 métodos do mesmo arquivo (peeraddress e bytearray).

h>

| # | Arquivo | Classe::método |
| --- | --- | --- |
| 1 | testalgorithm.cpp | TestAlgorithm::testHasMappedType |
| 2 | testbittorrentpeeraddress.cpp | TestBittorrentPeerAddress::testParse |
| 3 | testbittorrentpeeraddress.cpp | TestBittorrentPeerAddress::testOperatorLessThan |
| 4 | testbittorrenttorrentdescriptor.cpp | TestBittorrentTorrentDescriptor::testParseMagnetFiltersUnsupportedTrackers |
| 5 | testbittorrenttrackerentry.cpp | TestBittorrentTrackerEntry::testParseTrackerEntries |
| 6 | testconceptsexplicitlyconvertibleto.cpp | TestExplicitlyConvertibleTo::testExplicitlyConvertibleTo |
| 7 | testconceptsstringable.cpp | TestConceptsStringable::testStringable |
| 8 | testglobal.cpp | TestGlobal::testAsConst |
| 9 | testhttprequestparser.cpp | TestHttpRequestParser::testQueryParameters |
| 10 | testorderedset.cpp | TestOrderedSet::testRemove |
| 11 | testpath.cpp | TestPath::testIsValid |
| 12 | testutilsbytearray.cpp | TestUtilsByteArray::testSplitToViews |
| 13 | testutilsbytearray.cpp | TestUtilsByteArray::testUnquote |
| 14 | testutilscompare.cpp | TestUtilsCompare::testNaturalCompareCaseInsensitive |
| 15 | testutilsdict.cpp | TestUtilsDict::testDictTake |
| 16 | testutilsfs.cpp | TestUtilsFs::testToValidFileName |
| 17 | testutilsgzip.cpp | TestUtilsGzip::testDecompress |
| 18 | testutilsio.cpp | TestUtilsIO::testReadFile |
| 19 | testutilsmisc.cpp | TestUtilsMisc::testfriendlyUnitCompact |
| 20 | testutilsnet.cpp | TestUtilsNet::testResolveForwardedClientAddress |

**Recorte temporal.** Esta leitura descreve o estado **anterior** à Etapa 6. Por isso o critério _Repeatable_ reprova testfriendlyUnitCompact. Depois da correção do locale, esse teste passa.

## 7.2. Como as asserções foram contadas

-   Contam-se as macros do Qt Test: QCOMPARE, QCOMPARE_EQ/NE/LT/LE/GT/GE, QVERIFY, QVERIFY2 e QVERIFY_THROWS_EXCEPTION.
-   static_assert é contado à parte, porque é verificação de compilação.
-   Quando a asserção está dentro de laço ou é chamada por linha de dados (QTest::newRow), o número de **execuções** aparece ao lado do número escrito.
-   Asserções em funções auxiliares do arquivo (por exemplo testCompare) são contadas como auxiliares.
-   QFAIL não é asserção e não entra na conta.
-   A contagem foi feita por script (testes/contar_assercoes.py), que remove comentários e literais antes de contar, e conferida à mão nos testes menores.

## 7.3. Asserções — síntese

h>

| Medida | Valor |
| --- | --- |
| Métodos analisados | 20 |
| Arquivos cobertos | 18 |
| Asserções de runtime escritas | **231** |
| Asserções em auxiliar (testCompare) | +3 |
| Total de verificações | **234** |
| static_assert | **15** |
| Métodos só de compilação | 3 (1, 6 e 7) |
| Maior método por asserções | testIsValid (84; 115 execuções) |
| Menor método com runtime | testParse (5) |
| Média por método | 11,6 (231/20) |
| Testes com laço | 4 |
| Testes data-driven | 1 (testQueryParameters, 10 linhas) |
| QEXPECT_FAIL / QSKIP | 0 / 0 |

**Asserções escritas × execuções.** Uma asserção é uma linha de verificação no código; uma execução é cada vez que essa linha roda, o que inclui laços e dados de teste. O teste data-driven de testQueryParameters roda 4 asserções em 10 linhas de dados, ou seja, 40 execuções. Os dois números não devem ser somados. As 15 static_assert ficam fora do total de runtime porque são verificadas pelo compilador.

## 7.4. Avaliação FIRST

h>

| Critério | Situação | Evidência |
| --- | --- | --- |
| **F**ast | Atende nos 20 | Todos rodam em memória; a suíte leva de 2,27 s a 11,4 s |
| **I**ndependent | Atende em 19; **1 ressalva** | testNaturalCompareCaseInsensitive depende do initTestCase, que muda o locale global; não depende de outro teste, mas de configuração global que outro slot usa |
| **R**epeatable | Atende em 16; 3 ressalvas e **1 falha** | Falha: testfriendlyUnitCompact esperava ponto e recebia vírgula em pt-BR. Ressalvas: testIsValid (#ifdef Q_OS_*), testReadFile (arquivos e /dev/) e o compare (exige locale inglês) |
| **S**elf-validating | Atende em 17; **3 ressalvas** | Os métodos 1, 6 e 7 só validam por static_assert; a prova é o build, não a execução |
| **T**imely | **Não confirmável** nos 20 | A cópia tem um único commit (fa3ffd5), que já contém todos os testes |

Detalhes por critério:

-   **Fast.** O maior método (testIsValid, 84 asserções e laço de 32) continua trivial, porque são operações de string em QChar.
-   **Independent.** Cada slot é independente e cada arquivo é um executável separado (QTEST_APPLESS_MAIN). A ressalva do método 14 é de fixture global.
-   **Repeatable.** Os demais testes usam entradas literais, sem disco, rede, tempo ou aleatoriedade. testDecompress usa compressão real, mas o round-trip é determinístico.
-   **Self-validating.** Os testes de runtime informam pelo código de saída do Qt Test. Os testes de compilação “passam” em runtime sem executar verificação.
-   **Timely.** O commit único impede confirmar quando cada teste foi escrito. Indícios: os testes cobrem utilitários estáveis, e testutilsmisc manteve a expectativa 0.97 mesmo com a função usando QLocale::system() — indício de que o teste não acompanhou a mudança de comportamento.

## 7.5. Dublês de teste

**Nenhum dos 20 métodos usa dublê de teste (mock, stub, fake, spy ou dummy). O caso que mais se aproxima é testStringable, mas os tipos B e C não são stubs pela definição de Meszaros: nenhum método deles é chamado e eles não substituem dependência alguma. São tipos de sondagem que existem apenas para o static_assert do teste:**

h>

| Elemento | Onde | Classificação |
| --- | --- | --- |
| Tipo A (struct vazio) | testStringable | _dummy_: só preenche o caso negativo |
| Tipo B (só B(QString)) | testStringable | _tipo de sondagem: prova, na compilação, que só o construtor não basta_ |
| Tipo C (só toString) | testStringable | _tipo de sondagem: prova, na compilação, que só toString não basta_ |
| Tipo D (construtor + toString) | testStringable | tipo de apoio do caso positivo; também não é dublê |
| QLatin1StringView::tokenize | testSplitToViews | oráculo de referência: as duas funções rodam de verdade |
| testdata/*, /dev/null, /dev/zero | testReadFile | fixtures reais, não fakes |
| TestData[], QLocale::setDefault | testutilscompare | massa de dados e estado global, não dublês |

Os outros 18 métodos exercitam o componente real (Path, OrderedSet, Dict, Gzip + zlib, IO + sistema de arquivos, libtorrent, Http::RequestParser, QHostAddress). Não há framework de mock no projeto.

A consequência de não usar dublês: os testes são mais realistas, mas falham por ambiente (caso testutilsmisc) e não distinguem “regressão do qBittorrent” de “diferença de plataforma” sem leitura do código.

## 7.6. Leitura e relação com as outras etapas

-   **Os testes são de regressão de utilitários, com oráculos precisos.** As asserções comparam valores exatos (a,c, 0.97 K, e580bc2b, listas ordenadas), não “funcionou/não funcionou”.
-   **O ponto fraco está onde não há dublê.** testutilsmisc depende do locale do sistema e falha; testutilscompare depende de locale global. Nos dois, o teste mede o ambiente junto com o código.
-   **Onde não há teste, há complexidade.** TransferListModel (média 15,59; headerData 66) e TorrentsController::addAction (28) estão em 0% de cobertura. Os testes cobrem peças pequenas, não os hotspots.
-   **Integração testada é só a costura mínima.** TorrentDescriptor::parse atravessa a libtorrent com 5 asserções, mas não cobre sessionimpl, torrentimpl nem o ciclo de vida de um torrent.

## 7.7. Limitações

-   A contagem é estática; as execuções são estimadas por laços e dados.
-   static_assert não falha em runtime: “passar” o executável não valida esses testes.
-   Timely não é verificável pelo histórico; os indícios estão declarados como indícios.
-   A amostra é de 20 de 67 slots (70 no estado atual). testutilsnumber, testutilsstring, testutilsversion e outros slots ficaram fora.
-   A avaliação FIRST foi feita por leitura, sem rodar a suíte nesta etapa.

# 8. Etapa 6 — Melhoria de testabilidade

## 8.1. O problema: dependência oculta

Utils::Misc::friendlyUnitCompact(qint64) formatava números com Utils::String::fromDouble(), que por dentro chamava QLocale::system(). O teste não conseguia escolher o locale: o resultado dependia da máquina. Em pt-BR a saída é 0,97 K; o teste esperava 0.97 K.

Alcance real. friendlyUnitCompact tem um único chamador na tag: src/gui/macosdockbadge/badgeview.mm, o ícone do Dock no macOS. O valor da correção não está no número de chamadores dela, e sim em Utils::String::fromDouble, que ela usa e que é chamada em várias telas da GUI e na WebUI. Corrigir fromDouble melhora a testabilidade de todos esses pontos, não só do ícone do Dock.

Teste → friendlyUnitCompact(bytes) → fromDouble(value) → QLocale::system()

A dependência estava **oculta** dois níveis abaixo da função testada. Quem chamava friendlyUnitCompact(bytes) não tinha como saber que o resultado mudava com a configuração regional da máquina.

## 8.2. O princípio de projeto

O problema era uma **dependência oculta**: a função não declarava que precisava do locale, mas o lia no fundo da pilha. O princípio aplicado é o da **dependência explícita**: tudo de que a função precisa entra pela assinatura. Assim, a dependência fica visível para quem lê o código e controlável para quem testa. O ambiente continua sendo usado em produção, mas só na sobrecarga antiga, que é a porta de entrada da GUI.

## 8.3. A solução

src/base/utils/misc.cpp:

QString Utils::Misc::friendlyUnitCompact(const qint64 bytes)
{
// avoid 1000-1023 values, use next larger unit instead
const std::optional<SplitToFriendlyUnitResult> result = splitToFriendlyUnit(bytes, 1000);
if (!result)
return QCoreApplication::translate("misc", "Unknown", "Unknown (size)");

int precision = 0; // >= 100
if (result->value < 10)
precision = 2; // 0 - 9.99
else if (result->value < 100)
precision = 1; // 10 - 99.9

return Utils::String::fromDouble(result->value, precision)
// use only one character for unit representation
+ QChar::Nbsp + unitString(result->unit, false)[0];
}

src/base/utils/string.cpp (dependência oculta):

QString Utils::String::fromDouble(const double n, const int precision)
{
/* HACK because QString rounds up. ... */

const double prec = std::pow(10.0, precision);
return QLocale::system().toString(std::floor(n * prec) / prec, 'f', precision);
}

E o teste existente, que depende implicitamente do locale do Windows:

void testfriendlyUnitCompact() const
{
QCOMPARE(Utils::Misc::friendlyUnitCompact(500), (u"500" + QChar::Nbsp + u"B"));
QCOMPARE(Utils::Misc::friendlyUnitCompact(1000), (u"0.97" + QChar::Nbsp + u"K"));
// ...
}

// antes
QString fromDouble(double n, int precision);
QString friendlyUnitCompact(qint64 bytes);

// depois
QString fromDouble(double value, int precision, const QLocale &locale);
QString friendlyUnitCompact(qint64 bytes, const QLocale &locale);

As sobrecargas antigas continuam existindo e chamam QLocale::system(), para não quebrar os chamadores. Isso é **injeção explícita da dependência por parâmetro**, uma forma parcial de inversão de controle. Não houve contêiner de injeção, interface ou fábrica; por isso o relatório não afirma “inversão de controle completa”.

## 8.4. Trecho real do teste: en_US

void testfriendlyUnitCompact() const
{
const QLocale locale {QLocale::English, QLocale::UnitedStates};
const QChar nbsp {QChar::Nbsp};

QCOMPARE(Utils::Misc::friendlyUnitCompact(500, locale), (u"500" + nbsp + u"B"));
QCOMPARE(Utils::Misc::friendlyUnitCompact(1000, locale), (u"0.97" + nbsp + u"K"));
QCOMPARE(Utils::Misc::friendlyUnitCompact(10000000, locale), (u"9.53" + nbsp + u"M"));
// ... 11 casos no total
}

## 8.5. Trecho real do teste: pt_BR

O mesmo binário testa o formato brasileiro em um slot separado:

void testfriendlyUnitCompactWithPortugueseLocale() const
{
const QLocale locale {QLocale::Portuguese, QLocale::Brazil};
const QChar nbsp {QChar::Nbsp};

QCOMPARE(Utils::Misc::friendlyUnitCompact(500, locale), (u"500" + nbsp + u"B"));
QCOMPARE(Utils::Misc::friendlyUnitCompact(1000, locale), (u"0,97" + nbsp + u"K"));
QCOMPARE(Utils::Misc::friendlyUnitCompact(10000000, locale), (u"9,53" + nbsp + u"M"));
}

## 8.6. Por que ficou mais fácil testar isoladamente

-   **Sem estado global.** O teste não chama QLocale::setDefault, que mudaria o locale de todo o processo e afetaria outros slots.
-   **Dois locales no mesmo processo.** O caso en_US (ponto decimal) e o caso pt_BR (vírgula) rodam um depois do outro, sem reiniciar o executável.
-   **Resultado previsível.** A saída depende só da entrada (bytes, locale). Antes, o mesmo código podia passar em uma máquina e falhar em outra.
-   **Falha com significado.** Se o teste quebrar agora, a causa é uma mudança na formatação, não a configuração do computador de quem rodou a suíte.
-   **Contrato documentado.** A assinatura mostra a dependência, então um novo chamador sabe que pode escolher o locale.

## 8.7. Arquivos modificados

Cinco arquivos, +40/−13:

h>

| Arquivo | Mudança |
| --- | --- |
| src/base/utils/string.h | declaração de fromDouble com QLocale |
| src/base/utils/string.cpp | implementação com o locale recebido |
| src/base/utils/misc.h | declaração de friendlyUnitCompact com QLocale |
| src/base/utils/misc.cpp | passa o locale para fromDouble; sobrecarga antiga delega |
| test/testutilsmisc.cpp | teste fixa o locale (en_US) e ganha um slot pt_BR |

Patch completo: ETAPA6-REFATORACAO.patch.

## 8.8. Resultado

h>

| Medida | Antes | Depois |
| --- | --- | --- |
| Suíte completa | 22/23 | **23/23** |
| testfriendlyUnitCompact em pt-BR | falha | **passa** |
| Locales testáveis | só o do sistema | en_US e pt_BR |
| testutilsmisc (execução direta) | 24 passed, 1 failed | **25 passed, 0 failed** |

O custo foi baixo: nenhuma mudança de arquitetura, só um parâmetro a mais. O benefício é que o teste verifica os dois formatos e não depende mais da configuração regional da máquina.

# 9. Etapa 7 — Novos testes

## 9.1. Função escolhida

**Utils::Misc::userFriendlyDuration(qlonglong seconds, qlonglong maxCap, TimeResolution resolution)** em src/base/utils/misc.cpp:230-269.

A escolha partiu da medição no build instrumentado, no estado atual da branch (Etapa 6 aplicada, sem os testes novos):

h>

| Função em misc.cpp | C0 | C1 |
| --- | --- | --- |
| userFriendlyDuration | **0/25 (0%)** | **0/42 (0%)** |
| friendlyUnit | 0/7 | 0/10 |
| parseHtmlLinks | 0/12 | 0/18 |
| languageToLocalizedString | 0/79 | 0/86 |
| isTorrentLink | 0/5 | 0/10 |
| isPreviewable | 0/8 | 0/18 |
| arquivo misc.cpp | 22/196 (11,22%) | 12/276 (4,35%) |

Por que essa função:

-   **Relevância.** É o texto de duração mostrado na interface: ETA dos torrents, tempo ativo, “terminado há…”, próximo anúncio do tracker, além da API Lua (luafunctions.cpp:159).
-   **Cobertura nula.** Nenhum teste do repositório a executava, e ela concentra 25 linhas e 42 branches.
-   **Entradas variadas e determinísticas.** Segundos negativos, zero, segundos, minutos, horas, dias e anos; limite (maxCap) atingido ou não; resolução Minutes abaixo de 1 minuto. Só depende de QCoreApplication::translate, que nos testes devolve as strings-fonte, então é repetível em qualquer locale.
-   **Sem duplicação.** testfriendlyUnitCompact cobre outra função (tamanho formatado), não a duração.

## 9.2. Estudo da função

QString Utils::Misc::userFriendlyDuration(const qlonglong seconds, const qlonglong maxCap,
const TimeResolution resolution)
{
if (seconds < 0)
return C_INFINITY;
if ((maxCap >= 0) && (seconds >= maxCap))
return C_INFINITY;

if (seconds == 0)
return u"0"_s;

if (seconds < 60)
{
if (resolution == TimeResolution::Minutes)
return QCoreApplication::translate("misc", "< 1m", "< 1 minute");

return QCoreApplication::translate("misc", "%1s", "e.g: 10 seconds").arg(QString::number(seconds));
}

qlonglong minutes = (seconds / 60);
if (minutes < 60)
return QCoreApplication::translate("misc", "%1m", "e.g: 10 minutes").arg(QString::number(minutes));

qlonglong hours = (minutes / 60);
if (hours < 24)
{
minutes -= (hours * 60);
return QCoreApplication::translate("misc", "%1h %2m", "e.g: 3 hours 5 minutes")
.arg(QString::number(hours), QString::number(minutes));
}

qlonglong days = (hours / 24);
if (days < 365)
{
hours -= (days * 24);
return QCoreApplication::translate("misc", "%1d %2h", "e.g: 2 days 10 hours")
.arg(QString::number(days), QString::number(hours));
}

qlonglong years = (days / 365);
days -= (years * 365);
return QCoreApplication::translate("misc", "%1y %2d", "e.g: 2 years 10 days")
.arg(QString::number(years), QString::number(days));
}

-   **Responsabilidade:** transformar segundos no texto curto de duração (segundos, minutos, horas, dias, anos), truncando as unidades menores e respeitando um limite máximo.
-   **Parâmetros:** seconds (duração; negativo = desconhecida), maxCap (limite a partir do qual mostra ∞; -1 desativa) e resolution (Seconds/Minutes, usado só abaixo de 1 minuto; o padrão do cabeçalho é Minutes).
-   **Retorno:** QString; C_INFINITY (∞) para desconhecido ou estourado, 0 para zero, e textos como 30s, < 1m, 1h 1m, 1d 1h, 1y 0d.
-   **Condições:** cinco faixas e duas decisões sobre unidade e resolução.
-   **Testes existentes:** nenhum direto.

## 9.3. Os 21 casos

h>

| Caso | Entrada (seconds, maxCap, resolução) | Esperado |
| --- | --- | --- |
| 1 | -1, -1, Seconds | ∞ (desconhecida) |
| 2 | 0, -1, Seconds | 0 |
| 3 | 1, -1, Seconds | 1s |
| 4 | 30, -1, Seconds | 30s |
| 5 | 59, -1, Seconds | 59s (limite da faixa) |
| 6 | 30, -1, Minutes | < 1m |
| 7 | 59, -1, Minutes | < 1m |
| 8 | 60, -1, Minutes | 1m (resolução não se aplica) |
| 9 | 90, -1, Seconds | 1m (truncamento) |
| 10 | 3599, -1, Seconds | 59m |
| 11 | 3600, -1, Seconds | 1h 0m |
| 12 | 3661, -1, Seconds | 1h 1m |
| 13 | 86399, -1, Seconds | 23h 59m |
| 14 | 86400, -1, Seconds | 1d 0h |
| 15 | 90000, -1, Seconds | 1d 1h |
| 16 | 31536000, -1, Seconds | 1y 0d (365 dias) |
| 17 | 31622400, -1, Seconds | 1y 1d |
| 18 | 2000000000, -1, Seconds | 63y 153d |
| 19 | 100, 100, Seconds | ∞ (limite exato) |
| 20 | 99, 100, Seconds | 1m (abaixo do limite) |
| 21 | 604800, 604800, Seconds | ∞ (limite de uma semana) |

Faixas cobertas: entrada negativa ou desconhecida, zero, segundos (1 a 59), resolução e truncamento, minutos, horas, dias, anos e limite máximo.

## 9.4. Teste criado

O padrão segue a suíte: provedor _data com QTest::newRow e um slot que recupera as colunas.

void testUserFriendlyDuration_data() const
{
QTest::addColumn<qlonglong>("seconds");
QTest::addColumn<qlonglong>("maxCap");
QTest::addColumn<bool>("useMinutesResolution");
QTest::addColumn<QString>("expected");

QTest::newRow("negative is unknown") << qlonglong(-1) << qlonglong(-1) << false << C_INFINITY;
// ... as 21 linhas da tabela acima
}

void testUserFriendlyDuration() const
{
QFETCH(qlonglong, seconds);
QFETCH(qlonglong, maxCap);
QFETCH(bool, useMinutesResolution);
QFETCH(QString, expected);

const Utils::Misc::TimeResolution resolution = useMinutesResolution
? Utils::Misc::TimeResolution::Minutes
: Utils::Misc::TimeResolution::Seconds;

QCOMPARE(Utils::Misc::userFriendlyDuration(seconds, maxCap, resolution), expected);
}

Resultados:

$ ./testutilsmisc.exe -o resultado,txt
PASS : TestUtilsMisc::testUserFriendlyDuration(negative is unknown)
PASS : TestUtilsMisc::testUserFriendlyDuration(zero)
...
PASS : TestUtilsMisc::testUserFriendlyDuration(week cap reached exactly)
Totals: 25 passed, 0 failed, 0 skipped, 0 blacklisted

$ ctest --output-on-failure
100% tests passed out of 23

Nenhum teste existente foi prejudicado: 22/23 antes (falha de locale) e 23/23 depois das Etapas 6 e 7.

## 9.5. Comparação da cobertura

Medição com testes/cobertura_por_funcao.py sobre o mesmo build-cov. “Antes” é a branch com a Etapa 6 e os 23 testes passando, sem os testes novos; “depois” é a mesma branch com os 21 casos.

h>

| Medida | Antes | Depois |
| --- | --- | --- |
| userFriendlyDuration — C0 | 0/25 = **0%** | 25/25 = **100%** |
| userFriendlyDuration — C1 | 0/42 = **0%** | 29/42 = **69,05%** |
| misc.cpp — C0 | 22/196 = 11,22% | 47/196 = **23,98%** |
| misc.cpp — C1 | 12/276 = 4,35% | 41/276 = **14,86%** |
| Execuções da função | 0 | 21 |

[Image: Cobertura antes e depois]

**Figura 4 —** cobertura da função antes e depois dos 21 casos.

**O que melhorou.** A função passou de nunca executada a 100% de comandos cobertos; o arquivo misc.cpp dobrou o C0 e mais que triplicou o C1.

**O que passou a ser executado.** As cinco faixas da função, as quatro strings de unidade (%1s, %1m, %1h %2m, %1d %2h, %1y %2d) e as duas decisões de resolução (< 1m e %1s).

**O que passou a ser tomado.** Todos os branches de decisão: seconds < 0 (ambos), maxCap >= 0 e seconds >= maxCap (limite desativado, atingido e não atingido), seconds == 0 (ambos), seconds < 60 (ambos), resolution == Minutes (ambos), minutes < 60 (ambos), hours < 24 (ambos) e days < 365 (ambos).

**Os testes revelaram defeito?** Não. Documentaram dois comportamentos de borda que não estavam registrados: o truncamento inteiro (90 s → 1m, 99 s → 1m) e a precedência do limite sobre o zero (maxCap = 0 retornaria ∞ mesmo com 0 segundo; nenhum chamador passa 0, então o caso não foi adicionado).

**Os 13 branches restantes.** São branches de exceção (throw) gerados pelo compilador para temporários de QString/QChar nas linhas 245, 250, 256, 263 e

1.  Não são caminhos de decisão da função e não são atingíveis por entradas normais; os 29 branches de lógica estão cobertos. Uma reinspeção um a um não foi possível porque o gcov não abre fonte com “Á” no caminho.

## 9.6. Bônus não executados

-   **Teste de mutação (10.6).** Não executado. O alvo natural seria trocar seconds < 60 por <= 60, days < 365 por <= 365 ou >= do limite por >. Os casos 5, 8, 16–17, 19 e 21 detectariam essas mutações. Requer recompilar a produção com a mutação, rodar os testes (espera-se falha), reverter e recompilar. Por isso não se afirma que os testes matam todos os mutantes.
-   **Pull request (10.7). Não foi aberto. A contribuição está pronta como branch e patch (ETAPA7-NOVOS-TESTES.patch), para uma pessoa revisar, commitar e, se o grupo quiser, abrir o PR no repositório oficial.**

# 10. Síntese cruzada

## 10.1. As etapas se confirmam

h>

| Observação | Etapas que a sustentam |
| --- | --- |
| A pirâmide é quase toda unidade e não tem sistema | 2, 3, 5 |
| A cobertura se concentra em src/base, sobretudo utils e http | 2, 3, 5 |
| As classes de maior complexidade estão fora do alcance da suíte | 3, 4, 5 |
| Os testes usam componentes reais e oráculos precisos | 2, 5 |
| O problema de reprodutibilidade vinha de dependência oculta | 1, 5, 6 |
| Uma função de 25 linhas e 42 branches estava com 0% | 3, 4, 7 |

## 10.2. Onde os números se cruzam

-   **TransferListModel:** média de complexidade 15,59, headerData com 66 decisões e 0% de cobertura. É o ponto de maior risco da amostra.
-   **TorrentsController:** 67 métodos, 58 só delegam, LCOM4 = 59, cobertura 0%. É baixa coesão esperada de um controlador, mas sem teste.
-   **TorrentDescriptor: LCOM 0 (P = 0 em 21 pares, sem acessores; LCOM1 0), 42,96% de C0 e o único teste de integração com libtorrent. É o caso em que métrica, cobertura e teste concordam.**
-   **Preferences: 311 métodos get/set (200 analisados após excluir 111 acessores de um atributo), LCOM degenerado e 0% de cobertura. Mostra o limite da métrica, não um defeito do código.**
-   **misc.cpp:** 10,82% de C0 na Etapa 3 e 23,98% depois da Etapa 7. É a demonstração de que a contribuição funciona.

## 10.3. O que a análise não prova

-   Cobertura baixa não prova baixa qualidade; prova alcance pequeno.
-   LCOM alto não prova código ruim; prova que a métrica pune fachadas sem estado e classes de orquestração.
-   Ausência de teste de sistema não prova ausência de teste manual.
-   Nenhum teste de mutação foi feito, então não se afirma força dos testes.
-   A cópia local tem um commit, então Timely e autoria não são verificáveis.

# 11. Histórico Git e autoria

h>

| Item | Situação |
| --- | --- |
| Branch de trabalho | testes/melhoria-cobertura |
| HEAD | 36fbbd3a202b1c5be4a99de1cd03b23be999679f |
| main / origin/main | fa3ffd5 |
| Tag local release-5.3.1 | **não existe** (0 tags no repositório local) |
| Tag oficial (remota) | objeto a9c7d3a… → commit f3cfbccd…, 24/11/2026, assinatura PGP válida |
| Commits na branch | 23, todos de viiiioi500-cell <viiiioi500@gmail.com> |
| Outros autores | 1 commit do dependabot[bot] em branch remota |
| Integrantes com commit | só Victhor |
| Cersa, Luan e Ezequias | **0 commits** |
| Arquivos untracked na auditoria | 112 (relatórios, patches, cobertura/, metricas/, testes/, build-cov/) |

**O que isso significa.** As alterações de código das Etapas 6 e 7 estão no histórico da branch, mas a documentação e os dados de apoio não estão. O relatório declara que a autoria registrada é de um integrante; a divisão de trabalho existe fora do Git.

**O que o grupo precisa fazer** (não pode ser feito pelo agente):

1.  git add dos relatórios, patches, figuras, evidencias/, cobertura/, metricas/ e testes/, e um commit de documentação.
2.  Cada integrante configurar user.name e user.email e commitar a própria parte, ou o grupo registrar no relatório a limitação de autoria.
3.  Remover build-cov/ do índice (git rm -r --cached build-cov) e adicioná-lo ao .gitignore; hoje há 954 arquivos de build versionados, com .gcov modificados.
4.  git push -u origin testes/melhoria-cobertura (a branch está 22 commits à frente do remoto).
5.  Opcional: criar a tag local release-5.3.1 apontando para f3cfbccd… e explicar que o remoto é um repositório pessoal de estudos.

Nenhum commit foi criado por este trabalho. A auditoria completa está em AUDITORIA-GIT.md.

# 12. Dificuldades encontradas e soluções

h>

| Dificuldade | Como foi tratada |
| --- | --- |
| Caminho com mais de 250 caracteres quebra o moc | unidade virtual Q: |
| Build Debug não linka com libtorrent 2.1.3 | RelWithDebInfo; limitação declarada |
| cc1plus sem memória com muitos jobs | --parallel 3 (e --parallel 1 na build de cobertura) |
| ctest não achava os testes após reiniciar | recriar subst Q:; documentado na Etapa 1 |
| gcov grava caminho ANSI e “Área de Trabalho” quebra a leitura | cópia para C:\qbcov, só ASCII |
| gcovr falha na árvore inteira e soma cabeçalhos | HTML por diretório; totais por script deduplicado |
| gcovr com vários workers dá SanityCheckError | -j 1 |
| stamp mismatch em torrentimpl.cpp | apagar .gcno/.gcda/.obj e recompilar |
| Teste dependente de locale | refatoração da Etapa 6 |
| gcov não abre fonte com “Á” na reinspeção final | limitação declarada; 13 branches não reinspecionados um a um |
| Linha falsa Application::arguments no CSV | removida; total corrigido para 611 métodos |
| Parser de métricas por regex, não AST | dois números de CBO; limitação declarada |
| Um integrante só com commits | registrado; pendência para o grupo |

# 13. Conclusão

O qBittorrent 5.3.1 é um projeto grande, maduro e com boa organização de código, mas com cobertura de testes muito baixa: **1,39% das linhas e 0,80% dos branches**. A suíte é pequena, rápida e concentrada em utilitários de src/base. As camadas que o usuário mais usa (GUI, WebUI, sessão BitTorrent) não têm teste automatizado.

As métricas mostram onde isso pesa mais: TransferListModel tem a maior complexidade média (15,59) e headerData chega a 66 decisões, tudo com 0% de cobertura. TorrentsController e MainWindow repetem o padrão: muita complexidade, pouca coesão e nenhum teste.

O trabalho também mostrou que é possível melhorar sem grandes mudanças. A injeção do locale por parâmetro resolveu a única falha da suíte e tornou o teste repetível em en_US e pt_BR. Os 21 testes novos levaram uma função de 0% para 100% de linhas. Nenhuma dessas mudanças alterou o comportamento do produto.

**Trabalho futuro:**

1.  Escrever o mesmo tipo de teste para outras funções de src/base/utils; misc.cpp ainda tem muitas funções sem teste.
2.  Medir mutação para avaliar a força dos testes.
3.  Criar testes de integração para a camada session.
4.  Criar um teste de sistema mínimo da WebUI, que elevaria a cobertura de webui/api e de bittorrent.

# 14. Referências e evidências

## 14.1. Referências

BECK, K. **Test-Driven Development: By Example**. Boston: Addison-Wesley, 2002.

CHIDAMBER, S. R.; KEMERER, C. F. A metrics suite for object oriented design. **IEEE Transactions on Software Engineering**, v. 20, n. 6, p. 476-493, 1994.

CHIDAMBER, S. R.; KEMERER, C. F. Towards a metrics suite for object oriented design. In: **OOPSLA ’91**, 1991.

COHN, M. **Succeeding with Agile**. Boston: Addison-Wesley, 2009.

FOWLER, M. **Refactoring: Improving the Design of Existing Code**. 2. ed. Boston: Addison-Wesley, 2018.

HITZ, M.; MONTAZERI, B. Measuring coupling and cohesion in object-oriented systems. In: **ISMM’95**, 1995.

MCCABE, T. J. A complexity measure. **IEEE Transactions on Software Engineering**, v. SE-2, n. 4, p. 308-320, 1976.

MESZAROS, G. **xUnit Test Patterns**. Boston: Addison-Wesley, 2007.

VALENTE, M. T. Engenharia de Software Moderna: princípios e práticas para desenvolvimento de software com produtividade. Belo Horizonte: edição do autor, 2020.

GCC. **gcov — a Test Coverage Program**. Disponível em: https://gcc.gnu.org/onlinedocs/gcc/Gcov.html. Acesso em: 8 dez. 2026.

GCOVR. **gcovr documentation**. Disponível em: https://gcovr.com/. Acesso em: 8 dez. 2026.

LIZARD. **Lizard code complexity analyzer**. Disponível em: https://github.com/terryyin/lizard. Acesso em: 8 dez. 2026.

QBITTORRENT. **Repositório oficial**. Disponível em: https://github.com/qbittorrent/qBittorrent. Acesso em: 8 dez. 2026.

QT PROJECT. **Qt Test — Testing and Debugging**. Disponível em: https://doc.qt.io/qt-6/qttest-index.html. Acesso em: 8 dez. 2026.

## 14.2. Evidências por etapa

h>

| Etapa | Documento | Dados de apoio |
| --- | --- | --- |
| 0 | ETAPA0-ESCOLHA-PROJETO.md | contagem de arquivos e linhas |
| 1 | ETAPA1-EVIDENCIAS.md, ETAPA1-COMPLEMENTO-EXECUCAO-FINAL.md | evidencias/ctest-final-23de23.txt |
| 2 | ETAPA2-PIRAMIDE-TESTES.md, ETAPA2-COMPLEMENTO-PIRAMIDE.md | figuras/piramide-testes.svg |
| 3 | ETAPA3-COBERTURA.md, ETAPA3-COMPLEMENTO-COBERTURA.md | cobertura/resumo.txt, cobertura/por_arquivo.csv, cobertura/por_diretorio.csv, cobertura/gcovr/, figuras/cobertura-*.svg |
| 4 | ETAPA4-METRICAS.md, ETAPA4-COMPLEMENTO-METRICAS.md | metricas/lcom.csv, cbo.csv, complexidade.csv, resultados.json |
| 5 | ETAPA5-TESTES-QUALITATIVOS.md, ETAPA5-COMPLEMENTO-TESTES.md | testes/assercoes.csv, testes/contar_assercoes.py |
| 6 | ETAPA6-TESTABILIDADE.md, ETAPA6-COMPLEMENTO-TESTABILIDADE.md | ETAPA6-REFATORACAO.patch (+40/−13) |
| 7 | ETAPA7-CONTRIBUICAO.md, ETAPA7-COMPLEMENTO-CONTRIBUICAO.md | ETAPA7-NOVOS-TESTES.patch, testes/cobertura_*_misc.csv, figuras/etapa7-antes-depois.svg |
| — | AUDITORIA-GIT.md, REVISAO-GERAL-DOCUMENTACAO.md, PENDENCIAS-E-TAREFAS.md | histórico Git, auditoria da documentação e pendências |

# Apêndice A — Análise individual dos 20 métodos de teste

Fonte: testes/assercoes.csv, leitura de cada arquivo de test/ e ETAPA5-COMPLEMENTO-TESTES.md.

## A.1. Objetivo, verificações e asserções

Ass. = asserções de runtime escritas no corpo (cada uma conta 1, mesmo dentro de laço). S/A = static_assert. Exec. = execuções estimadas por leitura.

h>

| # | Método | O que verifica | Ass. | S/A | Exec. |
| --- | --- | --- | --- | --- | --- |
| 1 | testHasMappedType | O conceito aceita std::map, std::unordered_map, QHash e QMap; rejeita std::set, std::unordered_set e QSet | 0 | 7 | 0 |
| 2 | testParse | Vazio vira {}; 127.0.0.1:8080 e [::1]:8080 são aceitos; 1.2.3.4:80:80 e [2001::1]:80:80 viram {} | 5 | 0 | 5 |
| 3 | testOperatorLessThan | Vazio é menor que IP; comparação por IP e por porta; ordem inversa é falsa | 8 | 0 | 8 |
| 4 | testParseMagnetFiltersUnsupportedTrackers | Mantém http/https/udp/i2p (ws/wss só com TORRENT_USE_RTC); descarta HTML, ftp:// e 313131; confere trackers() e lt::add_torrent_params | 5 | 0 | 8 |
| 5 | testParseTrackerEntries | Divide por linha, ignora espaços e vazios, calcula tiers 0, 1, 3 e 6 | 10 | 0 | 10 |
| 6 | testExplicitlyConvertibleTo | const char * → std::string é aceito; o inverso é rejeitado | 0 | 2 | 0 |
| 7 | testStringable | A (vazio), B (só construtor) e C (só toString) são rejeitados; D (os dois) é aceito | 0 | 4 | 0 |
| 8 | testAsConst | Lista igual antes e depois; tipo do retorno é const | 4 | 2 | 4 |
| 9 | testQueryParameters | + vira espaço, %2B, %25, %20, separadores escapados, UTF-8 e dupla codificação (10 linhas) | 4 | 0 | 40 |
| 10 | testRemove | Remove só o elemento pedido, preserva a ordem e devolve true/false, inclusive em conjunto vazio | 10 | 0 | 10 |
| 11 | testIsValid | Aceita /, .., . e barras duplas; rejeita controles 0–31 e 127, :, ?, aspas, *, <, >, barra vertical, ponto ou espaço no fim e nomes reservados (CON); há blocos por SO | 84 | 0 | 115 |
| 12 | testSplitToViews | 30 entradas com Skip/KeepEmptyParts e separador vazio, / e //; compara com QLatin1StringView::tokenize | 4 | 0 | 60 |
| 13 | testUnquote | Remove aspas simples e duplas nas bordas, respeita o conjunto de aspas e não altera aspas desequilibradas (17 casos × 2 tipos) | 17 | 0 | 34 |
| 14 | testNaturalCompareCaseInsensitive | 29 pares (vazio, letras, números, emoji, abc100 × abc99) na ordem esperada | 0 | 0 | 29 |
| 15 | testDictTake | Devolve o valor, remove a chave e devolve nullopt quando a chave não existe, em QHash e QMap | 22 | 0 | 22 |
| 16 | testToValidFileName | /// vira _; substituto vazio devolve vazio; . vira vazio; " a/b " vira "ab" | 4 | 0 | 4 |
| 17 | testDecompress | compress devolve ok e dado diferente; decompress recupera abc | 4 | 0 | 4 |
| 18 | testReadFile | Limites 0 e 9 → ExceedSize, 10, 11 e −1 → sucesso; CRLF→LF com Text; NotExist com mensagem; /dev/null e /dev/zero | 25 | 0 | 25 |
| 19 | testfriendlyUnitCompact | 500 B, 0.97 K, 4.88 K, 14.6 K, 146 K, 976 K, 9.53 M, 9.31 G | 11 | 0 | 11 |
| 20 | testResolveForwardedClientAddress | Só confia em proxy confiável, descarta o último salto confiável, recusa entrada do cliente, resolve unknown/_hidden e trata IPv4 mapeado | 14 | 0 | 14 |
|  | **Total** |  | **231** | **15** | **403** (estimado) |

As 403 execuções são estimativa por leitura, não medição. O método 14 não tem asserção no próprio corpo: percorre testData e chama o auxiliar testCompare, que tem 3 QVERIFY2 e executa uma por caso.

## A.2. FIRST por método

Legenda: ✔ atende · ⚠ atende em parte · ✘ não atende. T fica ⚠ em todos porque o histórico não permite confirmar.

h>

| # | Método | F | I | R | S | T | Ressalva |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | testHasMappedType | ✔ | ✔ | ✔ | ⚠ | ⚠ | Só valida na compilação (7 static_assert) |
| 2 | testParse | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 3 | testOperatorLessThan | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 4 | testParseMagnetFiltersUnsupportedTrackers | ✔ | ✔ | ✔ | ✔ | ⚠ | libtorrent real; o número de trackers depende de TORRENT_USE_RTC |
| 5 | testParseTrackerEntries | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 6 | testExplicitlyConvertibleTo | ✔ | ✔ | ✔ | ⚠ | ⚠ | Só valida na compilação (2 static_assert) |
| 7 | testStringable | ✔ | ✔ | ✔ | ⚠ | ⚠ | Só valida na compilação (4 static_assert) |
| 8 | testAsConst | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 9 | testQueryParameters | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 10 | testRemove | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 11 | testIsValid | ✔ | ✔ | ⚠ | ✔ | ⚠ | Blocos #ifdef Q_OS_WIN / Q_OS_MACOS: o conjunto de asserções muda por SO |
| 12 | testSplitToViews | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 13 | testUnquote | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 14 | testNaturalCompareCaseInsensitive | ✔ | ⚠ | ⚠ | ✔ | ⚠ | Depende do locale global do initTestCase; falha com locale C |
| 15 | testDictTake | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 16 | testToValidFileName | ✔ | ✔ | ✔ | ✔ | ⚠ | — |
| 17 | testDecompress | ✔ | ✔ | ✔ | ✔ | ⚠ | Usa zlib real; o round-trip é determinístico |
| 18 | testReadFile | ✔ | ✔ | ⚠ | ✔ | ⚠ | Depende de testdata/* e de /dev/null e /dev/zero, que só existem no Unix |
| 19 | testfriendlyUnitCompact | ✔ | ✔ | ✘ | ✔ | ⚠ | Falhava em pt-BR; corrigido na Etapa 6 |
| 20 | testResolveForwardedClientAddress | ✔ | ✔ | ✔ | ✔ | ⚠ | — |

Resumo: **F** 20 ✔; **I** 19 ✔ e 1 ⚠; **R** 16 ✔, 3 ⚠ e 1 ✘; **S** 17 ✔ e 3 ⚠; **T** não confirmável nos 20.

## A.3. Dublês e classificação

h>

| Elemento | Onde | Classificação |
| --- | --- | --- |
| Tipo A | testStringable | _dummy_: só preenche o caso negativo |
| Tipo B | testStringable | _tipo de sondagem: prova, na compilação, que só o construtor não basta_ |
| Tipo C | testStringable | _tipo de sondagem: prova, na compilação, que só toString não basta_ |
| Tipo D | testStringable | tipo de apoio do caso positivo; também não é dublê |
| QLatin1StringView::tokenize | testSplitToViews | oráculo de referência |
| testdata/*, /dev/null, /dev/zero | testReadFile | fixtures reais |
| TestData[], QLocale::setDefault | testutilscompare | massa de dados e estado global |

Os outros 18 métodos não usam dublê: exercitam o componente real. Não há framework de mock no projeto.

## A.4. Escopo e limitações do apêndice

-   A contagem é estática; as execuções são estimadas por laços e dados.
-   Os 15 static_assert são dos 20 métodos da amostra. A pasta test/ tem 20 no total: os outros 5 estão em TestUtilsDict::testDictConcept, fora da amostra.
-   A leitura descreve o estado anterior à Etapa 6. Depois do patch, o teste 19 recebe o locale por parâmetro e passa em en_US e pt_BR.
-   A amostra é de 20 de 67 slots (70 no estado atual).

# Apêndice B — Como reproduzir

# 1) ambiente e build
subst Q: "<projeto>"
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=RelWithDebInfo -DTESTING=ON \
-DCMAKE_PREFIX_PATH=C:/msys64/ucrt64
cmake --build build --parallel 3

# 2) testes
cd build/test && ctest --output-on-failure

# 3) cobertura (build instrumentada; ver Etapa 3)
python cobertura/agregar-cobertura.py

# 4) métricas
python metricas/analisar_metricas.py

# 5) contagem de asserções
python testes/contar_assercoes.py

# 6) cobertura por função (antes/depois da Etapa 7)
python testes/cobertura_por_funcao.py src/base/utils/misc.cpp \
build-cov/src/base/CMakeFiles/qbt_base.dir/utils/misc.cpp.obj \
--csv testes/cobertura_funcoes_depois_misc.csv

# 7) aplicação dos patches
git apply ETAPA6-REFATORACAO.patch
git apply ETAPA7-NOVOS-TESTES.patch

Observações:

-   O subst Q: precisa existir antes de qualquer comando de build ou de CTest, porque os arquivos do CMake guardam o prefixo Q:.
-   A build de cobertura usa --parallel 1, por limite de RAM.
-   Os patches devem ser aplicados em uma cópia de trabalho, por uma pessoa, e revisados antes de qualquer commit.
