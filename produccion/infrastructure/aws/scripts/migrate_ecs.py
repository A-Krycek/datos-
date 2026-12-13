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
    # On first upgrade the previous release still has the legacy master settings.
    if any(item["name"] == "PG_USE_IAM" for item in container["environment"]):
        definition["executionRoleArn"] = physical("MigrationExecutionRole")
        if not definition["executionRoleArn"].startswith("arn:"):
            iam = session.client("iam")
            definition["executionRoleArn"] = iam.get_role(RoleName=definition["executionRoleArn"])["Role"]["Arn"]
        container["environment"] = [e for e in container["environment"] if e["name"] not in {"PG_USE_IAM", "PGUSER"}]
        secret = physical("DBMasterSecret")
        container["secrets"].extend([
            {"name": "PGUSER", "valueFrom": secret + ":username::"},
            {"name": "PGPASSWORD", "valueFrom": secret + ":password::"},
        ])
    container["environment"].append({"name": "PROVISION_RDS_ROLES", "value": "1"})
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
