import neptune

run = neptune.init_run(
    project="HCBU/test",
    api_token="eyJhcGlfYWRkcmVzcyI6Imh0dHBzOi8vYXBwLm5lcHR1bmUuYWkiLCJhcGlfdXJsIjoiaHR0cHM6Ly9hcHAubmVwdHVuZS5haSIsImFwaV9rZXkiOiI4OTNhZjM5OC1jOWVjLTQyNDItYmFhZi0xNjc0NDljOTczNzcifQ==",
)  # your credentials

params = {"learning_rate": 0.001, "optimizer": "Adam"}
run["parameters"] = params

for epoch in range(10):
    run["train/loss"].append(0.9**epoch)

run["eval/f1_score"] = 0.66

run.stop()
