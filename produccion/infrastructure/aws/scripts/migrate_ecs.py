"""Run the release migration against RDS before updating the four ECS services."""
import argparse

import boto3


def run(region, stack, image):
    session = boto3.Session(region_name=region)
    cf = session.client("cloudformation")
    ecs = session.client("ecs")

    def physical(name):
        resource = cf.describe_stack_resource(StackName=stack, LogicalResourceId=name)
        return resource["StackResourceDetail"]["PhysicalResourceId"]

    cluster = physical("EcoRAEEECSCluster")
    task = ecs.describe_task_definition(taskDefinition=physical("AuthTaskDefinition"))["taskDefinition"]
    keys = ("executionRoleArn", "taskRoleArn", "networkMode", "cpu", "memory",
            "requiresCompatibilities", "containerDefinitions")
    definition = {key: task[key] for key in keys}
    container = definition["containerDefinitions"][0]
    container.update(image=image, command=["python", "-m", "microservices.shared.migrations"])
    definition["family"] = task["family"] + "-migration"
    revision = ecs.register_task_definition(**definition)["taskDefinition"]["taskDefinitionArn"]
    try:
        result = ecs.run_task(cluster=cluster, taskDefinition=revision, launchType="FARGATE",
                              networkConfiguration={"awsvpcConfiguration": {
                                  "assignPublicIp": "ENABLED", "securityGroups": [physical("ECSTasksSecurityGroup")],
                                  "subnets": [physical("PublicSubnetA"), physical("PublicSubnetB")]}})
        if result.get("failures") or not result["tasks"]:
            raise RuntimeError(result.get("failures"))
        arn = result["tasks"][0]["taskArn"]
        ecs.get_waiter("tasks_stopped").wait(cluster=cluster, tasks=[arn])
        stopped = ecs.describe_tasks(cluster=cluster, tasks=[arn])["tasks"][0]
        if stopped["containers"][0].get("exitCode") != 0:
            raise RuntimeError(f"Migration failed: {arn} ({stopped.get('stoppedReason')})")
    finally:
        ecs.deregister_task_definition(taskDefinition=revision)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for argument in ("region", "stack", "image"):
        parser.add_argument(argument)
    run(**vars(parser.parse_args()))
