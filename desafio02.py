from abc import ABC, abstractmethod
from datetime import datetime


class Historico:
    def __init__(self):
        self.transacoes = []

    def adicionar(self, transacao):
        self.transacoes.append({
            "data": datetime.now(),
            "tipo": transacao.__class__.__name__,
            "valor": transacao.valor
        })

    def exibir(self):
        print("📜 Histórico de transações:")
        for t in self.transacoes:
            print(f"{t['data'].strftime('%d/%m/%Y %H:%M:%S')} - {t['tipo']}: R${t['valor']:.2f}")


class Cliente:
    def __init__(self, nome, cpf):
        self.nome = nome
        self.cpf = cpf
        self.contas = []

    def adicionar_conta(self, conta):
        self.contas.append(conta)

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def __str__(self):
        return f"{self.nome} (CPF: {self.cpf})"


class Conta(ABC):
    def __init__(self, numero, cliente):
        self.numero = numero
        self.cliente = cliente
        self.saldo = 0.0
        self.historico = Historico()
        cliente.adicionar_conta(self)

    @abstractmethod
    def sacar(self, valor):
        pass

    def depositar(self, valor):
        if valor > 0:
            self.saldo += valor
            self.historico.adicionar(Deposito(valor))
            print(f"✅ Depósito de R${valor:.2f} realizado.")
            return True
        print("❌ Valor inválido para depósito.")
        return False

    def exibir_saldo(self):
        print(f"💰 Saldo da conta {self.numero}: R${self.saldo:.2f}")

    def exibir_historico(self):
        self.historico.exibir()


class ContaCorrente(Conta):
    def __init__(self, numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self.limite = limite
        self.limite_saques = limite_saques
        self.saques_realizados = 0

    def sacar(self, valor):
        if self.saques_realizados >= self.limite_saques:
            print("❌ Limite de saques diários atingido.")
            return False
        if valor > self.limite:
            print("❌ Valor excede o limite de saque.")
            return False
        if valor > self.saldo:
            print("❌ Saldo insuficiente.")
            return False
        self.saldo -= valor
        self.saques_realizados += 1
        self.historico.adicionar(Saque(valor))
        print(f"✅ Saque de R${valor:.2f} realizado.")
        return True


class Transacao(ABC):
    @abstractmethod
    def registrar(self, conta):
        pass


class Deposito(Transacao):
    def __init__(self, valor):
        self.valor = valor

    def registrar(self, conta):
        conta.depositar(self.valor)


class Saque(Transacao):
    def __init__(self, valor):
        self.valor = valor

    def registrar(self, conta):
        conta.sacar(self.valor)


# 🧪 Exemplo de uso
cliente1 = Cliente("Lívia Souza", "123.456.789-00")
conta1 = ContaCorrente("0001", cliente1)

cliente1.realizar_transacao(conta1, Deposito(1000))
cliente1.realizar_transacao(conta1, Saque(200))
cliente1.realizar_transacao(conta1, Saque(150))
cliente1.realizar_transacao(conta1, Saque(100))  # 3º saque
cliente1.realizar_transacao(conta1, Saque(50))   # Excede limite

conta1.exibir_saldo()
conta1.exibir_historico()
