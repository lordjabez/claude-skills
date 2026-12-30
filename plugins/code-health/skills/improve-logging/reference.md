# Logging Reference

Open this for the inventory search patterns, the structured-line shape, and the
section for each language being changed. The workflow is in
[SKILL.md](SKILL.md).

## Inventory searches

Run the ones for the languages present. Each lists the calls that are logging
or are standing in for it. Exclude vendored and generated directories.

```bash
# Python
rg -n --type py '\bprint\(|\blogging\.(debug|info|warning|warn|error|exception|critical|basicConfig|getLogger)\(|\b(log|logger|LOG|LOGGER)\.(debug|info|warning|warn|error|exception|critical)\(|traceback\.print_exc|sys\.std(out|err)\.write'

# JavaScript and TypeScript
rg -n --type js --type ts '\bconsole\.(log|debug|info|warn|error|trace)\(|\b(log|logger)\.(trace|debug|info|warn|error|fatal)\(|process\.std(out|err)\.write'

# Java and Kotlin
rg -n --type java --type kotlin 'System\.(out|err)\.print|printStackTrace\(|\b(log|logger|LOG|LOGGER)\.(trace|debug|info|warn|error|severe|warning|fine)\('

# Go
rg -n --type go '\bfmt\.(Print|Fprint)|\blog\.(Print|Fatal|Panic)|\bslog\.|\b(logger|log)\.(Debug|Info|Warn|Error)'

# C#
rg -n --type cs 'Console\.(Write|Error)|Debug\.Write|Trace\.Write|\.Log(Trace|Debug|Information|Warning|Error|Critical)\('

# Shell
rg -n --type sh '\b(echo|printf)\b|\blogger\b'
```

For counts by level, append `-o` and pipe through `sort | uniq -c`.

Consumers of the current output:

```bash
rg -n -i 'metric.?filter|filter.?pattern|log.?group|subscription.?filter|logs insights|grok|fluent|logstash|vector|promtail'
rg -n 'caplog|assertLogs|capsys|capfd|LogCaptor|ListAppender|ITestOutputHelper|spyOn\(console'
```

## Shape of a structured line

One JSON object per line. The same keys in the same spelling in every service
that shares a log store.

| Field | Content |
| --- | --- |
| `timestamp` | ISO 8601, UTC, millisecond precision or better |
| `level` | The level name, spelled as the platform's queries expect |
| `logger` | Module or class that emitted the line |
| `message` | Constant text for this event |
| `request_id` / `job_id` / `trace_id` | Whatever ties the unit of work together |
| `service`, `version`, `environment` | Set once in configuration |
| Event fields | Identifiers, counts, `duration_ms`, outcome |
| `error.type`, `error.message`, `error.stack` | On failures, with the stack inside the object so the event stays on one line |

Pick one key style (snake_case is the common one) and one name per concept:
`user_id` everywhere, never `userId` in one module and `uid` in another. If
the log platform has a field convention, such as Elastic Common Schema or
OpenTelemetry's log attributes, follow it over this table.

Text output for a CLI or local tool keeps the same order on every line:
timestamp, level, logger, message, then `key=value` pairs.

## Python

- **Mechanism.** The standard `logging` module. Each module takes
  `logger = logging.getLogger(__name__)`. Configure once at the entry point
  with `logging.config.dictConfig`. Library code attaches nothing but a
  `NullHandler` to its top-level logger.
- **Lazy form.** `logger.info("Fetched %d rows from %s", n, table)`. An
  f-string formats even when the level is off. Guard expensive arguments with
  `logger.isEnabledFor(logging.DEBUG)`.
- **Errors.** `logger.exception("...")` inside an `except` block records the
  stack trace at ERROR. `exc_info=True` does the same at other levels.
- **Structure.** Pass event fields with `extra={...}`. JSON output needs a
  formatter: a short `logging.Formatter` subclass that builds a dict from the
  record and `json.dumps` it keeps the project on the standard library;
  `python-json-logger` and `structlog` are the usual dependencies when more is
  wanted.
- **Context.** A `contextvars.ContextVar` set at the start of a request or
  job, copied onto each record by a `logging.Filter` on the handler.
- **UTC.** Set `formatter.converter = time.gmtime`, or build the timestamp in
  the JSON formatter from `record.created`.
- **Cost.** `QueueHandler` with `QueueListener` moves slow handlers off the
  calling thread.
- **Also.** `logging.captureWarnings(True)` routes the `warnings` module
  through the same handlers. A `basicConfig` call in more than one module is a
  sign that configuration is scattered.
- **Lint.** Ruff rule sets `G` (logging format), `LOG` (logger usage), `T20`
  (print), and `TRY400` (`error` where `exception` belongs).
- **Web frameworks.** Django configures through the `LOGGING` setting, which
  is a `dictConfig` dict. Uvicorn and Gunicorn bring their own access and
  error loggers; route them through the same handler or the output will carry
  two formats.

## JavaScript and TypeScript (Node)

- **Mechanism.** Node has `console` and nothing with levels, fields, or
  context, so a service needs either a small wrapper that writes JSON lines to
  stdout or a library. `pino` is the common choice and the one to recommend
  when a dependency is acceptable. A codebase already on `winston` or `bunyan`
  stays there.
- **One instance.** Create the logger in one module and import it. Use child
  loggers (`logger.child({ component })`) for per-module fields.
- **Lazy form.** Pass an object and a constant message:
  `logger.info({ orderId, durationMs }, "order shipped")`. Check
  `logger.isLevelEnabled("debug")` before computing expensive arguments.
- **Errors.** Pass the `Error` itself, under pino's `err` key, so the stack is
  serialized. An error concatenated into a string loses it.
- **Context.** `AsyncLocalStorage` holds the request ID; a logger mixin or a
  per-request child logger adds it to each line.
- **Safety.** pino's `redact` option takes key paths to censor.
- **Lint.** ESLint `no-console` in server code.
- **Browser code.** `console` is the mechanism. Remove debugging leftovers,
  and send errors to whatever collector the project already uses.

## Java and Kotlin

- **Mechanism.** SLF4J as the API, over the backend the framework ships
  (Logback in Spring Boot). One
  `private static final Logger log = LoggerFactory.getLogger(Foo.class);`
  per class, or Lombok's `@Slf4j` where Lombok is already in use.
- **Lazy form.** `log.info("Shipped order {} in {} ms", id, ms)`. String
  concatenation formats even when the level is off. Guard expensive arguments
  with `log.isDebugEnabled()`.
- **Errors.** Pass the throwable as the last argument, with no placeholder,
  to get the stack trace. `e.printStackTrace()` bypasses the logger.
- **Context.** `MDC.put("requestId", id)` in a servlet filter or interceptor,
  cleared in `finally`. MDC is per thread, so executors and reactive code
  need it copied across.
- **Structure.** Spring Boot 3.4 and later emits JSON through the
  `logging.structured.format.console` property. Elsewhere, Logback takes
  `logstash-logback-encoder` and Log4j 2 has `JsonTemplateLayout`. SLF4J 2's
  fluent API (`log.atInfo().addKeyValue("orderId", id).log("shipped")`) adds
  fields.
- **Cost.** Wrap file or network appenders in an async appender.

## Go

- **Mechanism.** `log/slog` in the standard library (Go 1.21 and later).
  Build one handler in `main` (`slog.NewJSONHandler(os.Stdout, opts)`), set
  it with `slog.SetDefault`, and pass loggers or use the default.
- **Fields.** `slog.Info("order shipped", "order_id", id, "duration_ms", ms)`,
  or typed `slog.Int` and `slog.String` attributes on hot paths.
  `logger.With(...)` attaches fields once.
- **Context.** Use the `InfoContext` family and a handler that reads the
  request ID from the `context.Context`.
- **Lazy and safe.** A type implementing `slog.LogValuer` computes or redacts
  its value only when the line is emitted.
- **Legacy.** `log.Printf` and `fmt.Println` diagnostics move to `slog`.
  `log.Fatal` outside `main` hides an exit from callers; return the error.

## .NET (C#)

- **Mechanism.** `Microsoft.Extensions.Logging`, with `ILogger<T>` injected.
  Providers and levels are configured in the host builder and
  `appsettings.json`.
- **Lazy form.** Message templates with named placeholders:
  `logger.LogInformation("Shipped order {OrderId} in {DurationMs} ms", id, ms)`.
  String interpolation formats eagerly and loses the field names. The
  `[LoggerMessage]` source generator gives the cheapest calls on hot paths.
- **Errors.** Pass the exception as the first argument.
- **Context.** `logger.BeginScope(...)` with a dictionary of fields.
- **Structure.** `AddJsonConsole()`, or Serilog where it is already in use.
- **Lint.** Analyzers CA2254 (template should be constant) and CA1848 (use
  `LoggerMessage`).

## Shell

One function, used everywhere, writing to stderr so stdout stays clean for
data:

```bash
log() { printf '%s %-5s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$1" "${*:2}" >&2; }
log INFO "Synced $count files"
```

Plain `echo` that produces the script's output stays as it is.

## Platforms

- **Containers.** Write to stdout and stderr and let the platform collect.
  File handlers and rotation inside a container are usually leftovers.
- **AWS Lambda.** The function's logging configuration can set the log format
  to JSON and the application log level without code changes, and the managed
  runtimes then emit standard-library log calls as JSON with the request ID.
  Check for it in the infrastructure code before adding a formatter. Powertools
  for AWS Lambda has a Logger with more context handling, if a dependency is
  acceptable.
- **systemd.** journald adds its own timestamp and can read priority prefixes,
  but keep the application's timestamp when the logs are also shipped
  elsewhere.
- **Other languages.** Apply the same areas with the ecosystem's standard
  facade (Rust's `tracing` or `log`, Ruby's `Logger` and `Rails.logger`), and
  check current documentation for the idioms.
