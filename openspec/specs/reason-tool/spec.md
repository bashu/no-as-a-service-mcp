# reason-tool Specification

## Purpose

Gives MCP clients a random, polite way to say no, picked from a catalog of reasons shipped with the server.

## Requirements

### Requirement: Reason catalog

The server SHALL read its catalog of reasons from `reasons.json` next to the server code, once at startup. Every
reason it returns MUST come from this catalog, unchanged.

#### Scenario: Catalog is read once

- **GIVEN** the server has started
- **WHEN** the `reason` tool is called repeatedly
- **THEN** each call is answered from the catalog read at startup, without reading the file again

#### Scenario: Startup from another directory

- **WHEN** the server is started with a working directory other than the one holding the server code
- **THEN** it still finds and reads the catalog

### Requirement: Reason tool

The server SHALL expose exactly one MCP tool, named `reason`, that takes no arguments and returns one reason picked
at random from the catalog as text.

#### Scenario: Tool is listed

- **WHEN** a client lists the server's tools
- **THEN** the list contains only `reason`, with a description and an input schema that accepts no arguments

#### Scenario: Tool returns a reason

- **WHEN** a client calls `reason`
- **THEN** the result is a single text item whose value is an entry of the catalog

#### Scenario: Results vary

- **GIVEN** the catalog has more than one entry
- **WHEN** a client calls `reason` many times
- **THEN** more than one distinct reason is returned

### Requirement: Read-only tool hints

The `reason` tool SHALL be annotated as read-only and as not acting on the outside world.

#### Scenario: Annotations are advertised

- **WHEN** a client lists the server's tools
- **THEN** `reason` carries the read-only hint set to true and the open-world hint set to false
