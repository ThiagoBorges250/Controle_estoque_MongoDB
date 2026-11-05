<<<<<<< HEAD
# Controle de Estoque – Python + MongoDB Atlas

CRUD simples no terminal para gerenciar produtos de um estoque.

## Como rodar

1. Instale as dependências:
   ```
   pip install -r requirements.txt
   ```
2. Copie `.env.example` para `.env` e coloque sua string de conexão do MongoDB Atlas.
3. Execute:
   ```
   python estoque.py
   ```

## Funcionalidades

- **Create:** `insert_one` (índice único no campo `codigo`)
- **Read:** `find` / `find_one` com filtros (`$regex`, `$lt`, `$gte`, `$lte`) e `sort`
- **Update:** `update_one` com `$set` e `$inc`
- **Delete:** `delete_one`

## Estrutura do documento

```json
{
  "codigo": "P001",
  "nome": "Geladeira",
  "categoria": "Eletrodomesticos",
  "quantidade": 10,
  "preco": 2500.00,
  "criado_em": "2026-11-04T11:30:00"
}
```
=======
# Controle_estoque_MongoDB
>>>>>>> ace2dd499aed4d486964e7410850792cd2bf96ac
