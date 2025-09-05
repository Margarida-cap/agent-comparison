from langsmith import Client

# from agent.graph import graph
from dotenv import load_dotenv
load_dotenv()
import os
from agent import graph     
# from langsmith import aevaluate, evaluate



# C001,Steven Jones,1989-06-25,202-65-6530,"8730 Lisa Row, New Sharon, TN 15514",AE,Financial manager,156222.76,True,High,Escalate
# C002,Richard Freeman,1995-07-04,221-97-3452,"",UZ,Secondary school teacher,,True,High,
#C994,No Income,1985-05-05,ZEROINC001, Lane,CA,Unemployed,0.0,False,High,Reject
# Create examples


# examples = [
#   {
#     "inputs": {
#        "customer" : {
#             "customer_id": "C001",
#             "name": "Jennifer Blankenship",
#             "dob": "1951-05-17",
#             "id_number": "4113372901",
#             "address": "4945 Dillon Meadow, Kaylafurt, WV 80900",
#             "nationality": "US",
#             "occupation": "Hydrologist",
#             "income": 194588.88,
#             "pep_flag": False
#         }

#     },
#     "outputs": {"risk_level": "high", "decision":"Escalate"},
#     "metadata": {"source": "Wikipedia"},
#   },
#   {
#     "inputs": {
#        "customer" : {
#             "customer_id": "C001",
#             "name": "Jennifer Blankenship",
#             "dob": "1951-05-17",
#             "id_number": "4113372901",
#             "address": "4945 Dillon Meadow, Kaylafurt, WV 80900",
#             "nationality": "US",
#             "occupation": "Hydrologist",
#             "income": 194588.88,
#             "pep_flag": False
#         }

#     },
#     "outputs": {"risk_level": "high", "decision":"Escalate"},
#     "metadata": {"source": "Wikipedia"},
#   }
# ]
client = Client()
# dataset = client.create_dataset(
#   dataset_name="TestData", description="Questions and answers about animal phylogenetics.",
# )

# # Prepare inputs, outputs, and metadata for bulk creation
# client.create_examples(
#   dataset_id=dataset.id,
#   examples=examples
# )



# from langsmith.schemas import Run, Example


# async def target(input: dict) -> dict:
#     # print("Input to graph:", input)
#     output = await graph.ainvoke(input)
#     # output = {
#     #     "risk_level": "high",
#     #     "decision": "escalate",
#     # }
#     print(output)
#     return output


from agent.context import Context

async def target_with_context(inputs: dict):
    # graph.ainvoke
    # runtime = Runtime(graph, context=Context())
    output = await graph.ainvoke(input={"customer": inputs}, context=Context)
    filtered_result = {
        "risk_level": output.get("risk_level"),
        "decision": output.get("decision")
    }
    return filtered_result


# target = example_to_state | graph

def decision_eval(inputs: dict, outputs: dict, reference_outputs: dict) -> bool:
    return outputs["decision"].lower() == reference_outputs["decision"].lower()

def risk_assessment(inputs: dict, outputs: dict, reference_outputs: dict) -> bool:
    return outputs["risk_level"].lower() == reference_outputs["risk_level"].lower()

# def example_to_state(inputs: dict) -> dict:
#   return {"messages": [{"role": "user", "content": inputs['question']}]}

# node_target = example_to_state | graph.nodes["risk_agent"] 

# node_target = graph
print(client.read_dataset(dataset_name="customer"))
async def main():
    results = await client.aevaluate(
        target_with_context,
        data= client.read_dataset(dataset_name="customer"),
        evaluators=[decision_eval, risk_assessment],
        description="Testing workflow performance"
        # max_concurrency=4, # optional, add concurrency
    )

import asyncio

asyncio.run(main())