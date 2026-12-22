import logging

import sentry_sdk
from sentry_sdk.integrations.aws_lambda import AwsLambdaIntegration
from sentry_sdk.integrations.logging import LoggingIntegration

from .settings import ENVIRONMENT, PROJECT_NAME, SENTRY_DSN
from .utils.logger import logger
from .utils.trace import Trace

if ENVIRONMENT in ["staging", "sandbox", "production"]:
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[
            AwsLambdaIntegration(),
            LoggingIntegration(
                level=logging.DEBUG,
                event_level=logging.CRITICAL,
            ),
        ],
        environment=ENVIRONMENT,
    )

logger.logger.setLevel(logging.DEBUG)

# initialize trace logging
Trace.initializing_logging(f"%(trace_id)s:%(levelname)s:{PROJECT_NAME}:%(message)s")
