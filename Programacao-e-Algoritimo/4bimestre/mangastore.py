produtos = ["One Piece", "Naruto", "Berserk", "Chainsaw Man", "Jujutsu Kaisen"]
precos = [35, 30, 50, 40, 38]
estoque = [10, 8, 5, 12, 7]

carrinho = []

print("================================")
print("       LOJA DE MANGÁ")
print("================================")

nome = input("Digite seu nome para cadastro: ")
print("Bem-vindo(a),", nome)

while True:
    print("\n===== MENU PRINCIPAL =====")
    print("1 - Pesquisar mangás")
    print("2 - Ver produtos")
    print("3 - Comprar mangá")
    print("4 - Ver carrinho")
    print("5 - Cadastrar produto")
    print("6 - Ver estoque")
    print("7 - Finalizar pedido")
    print("8 - Sair")

    opcao = input("Escolha uma opção: ")

    if opcao == "1":
        pesquisa = input("Digite o nome do mangá: ").lower()

        encontrado = False

        for i in range(len(produtos)):
            if pesquisa in produtos[i].lower():
                print("Mangá:", produtos[i])
                print("Preço: R$", precos[i])
                print("Estoque:", estoque[i])
                encontrado = True

        if encontrado == False:
            print("Mangá não encontrado.")

    elif opcao == "2":
        print("\n===== PRODUTOS =====")

        for i in range(len(produtos)):
            print(i + 1, "-", produtos[i])
            print("Preço: R$", precos[i])

    elif opcao == "3":
        print("\n===== COMPRAR MANGÁ =====")

        for i in range(len(produtos)):
            print(i + 1, "-", produtos[i], "- R$", precos[i])

        escolha = int(input("Digite o número do mangá: "))

        if escolha > 0 and escolha <= len(produtos):
            quantidade = int(input("Quantidade: "))
            posicao = escolha - 1

            if quantidade > 0 and quantidade <= estoque[posicao]:
                for i in range(quantidade):
                    carrinho.append(posicao)

                estoque[posicao] = estoque[posicao] - quantidade

                print("Produto adicionado ao carrinho!")

            else:
                print("Quantidade indisponível.")

        else:
            print("Produto inválido.")

    elif opcao == "4":
        print("\n===== SEU CARRINHO =====")

        total = 0

        if len(carrinho) == 0:
            print("Carrinho vazio.")

        else:
            for item in carrinho:
                print(produtos[item], "- R$", precos[item])
                total = total + precos[item]

            print("Total: R$", total)

    elif opcao == "5":
        print("\n===== CADASTRAR PRODUTO =====")

        novo_produto = input("Nome do mangá: ")
        novo_preco = float(input("Preço: R$ "))
        novo_estoque = int(input("Quantidade em estoque: "))

        produtos.append(novo_produto)
        precos.append(novo_preco)
        estoque.append(novo_estoque)

        print("Produto cadastrado com sucesso!")

    elif opcao == "6":
        print("\n===== ESTOQUE =====")

        for i in range(len(produtos)):
            print(produtos[i], "- Quantidade:", estoque[i])

    elif opcao == "7":
        print("\n===== FINALIZAR PEDIDO =====")

        if len(carrinho) == 0:
            print("Seu carrinho está vazio.")

        else:
            total = 0

            for item in carrinho:
                total = total + precos[item]

            print("Cliente:", nome)
            print("Valor total: R$", total)
            print("Pedido realizado com sucesso!")

            carrinho = []

    elif opcao == "8":
        print("Obrigado por visitar nossa loja!")
        break

    else:
        print("Opção inválida.")