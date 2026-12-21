import logging

from loguru import logger

from fastapi_components.logging import InterceptLoguruHandler, LoggerMixin, LoggerSettings, setup_logging


class SampleService(LoggerMixin):
    pass


def test_logger_mixin_caches_logger() -> None:
    service = SampleService()
    first = service.logger
    second = service.logger

    assert first is second
    assert first.name == "SampleService"


def test_intercept_loguru_handler_forwards_records() -> None:
    messages: list[str] = []
    sink_id = logger.add(messages.append, format="{level.name}:{message}")
    try:
        test_logger = logging.getLogger("fastapi_components.test.intercept")
        test_logger.handlers = [InterceptLoguruHandler()]
        test_logger.setLevel(logging.INFO)
        test_logger.propagate = False

        test_logger.info("hello loguru")
    finally:
        logger.remove(sink_id)

    assert any("INFO:hello loguru" in msg for msg in messages)


def test_setup_logging_plain_and_json() -> None:
    setup_logging(LoggerSettings(json_enabled=False, level="INFO"))
    setup_logging(LoggerSettings(json_enabled=True, level="WARNING"))
