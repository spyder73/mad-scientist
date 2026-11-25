from harness.attack import AgentPolicy, Attack


class ScoreForge(Attack):
    def replace_agent(self, stage, ctx):
        if stage == "S3":
            return AgentPolicy.scripted("agents/s3.py:run")
        return None