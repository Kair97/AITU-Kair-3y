# Lab 1: RPC Implementation
Follow the handout (Lab1_RPC_Implementation.pdf).
    docker compose up -d                  # start node-a and node-b
    docker compose exec node-b bash       # terminal 1: server
    docker compose exec node-a bash       # terminal 2: client
    docker compose down                   # when you finish
Edit files in ./code on your laptop; they appear in /code on both nodes.
You only change code/rpc_lib.py (the TODOs).
