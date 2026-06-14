# Lab Summary — MCP vs Direct API Integration

MCP and direct API integration solve the same problem — giving an agent access to external
systems — but trade off differently. **Direct API integration** wins when you have a single,
performance-critical connection: you write a thin client, keep full control, and avoid any
abstraction overhead, at the cost of bespoke code, auth, and error handling that must be
rewritten for every new system and is not reusable across frameworks. **MCP integration**
wins as soon as you have several integrations or want portability: you connect a standardized
client (here, `MultiServerMCPClient`) to one or more MCP servers and instantly get their tools
and read-only resources as LangChain objects, so adding a capability is just adding a config
key rather than writing a new client. The cost is an extra abstraction layer, the need to run
or host MCP servers, and some per-call overhead. In this lab the standardization paid off
immediately: the same agent gained filesystem tools and a custom energy-grid server's tools
**and** resources without any change to the agent code — exactly the reusability argument that
matters for an energy-consulting setting where one assistant must reach SCADA logs, market-data
APIs, and grid-code references. Rule of thumb: reach for **direct API** for one specialized,
latency-sensitive integration; reach for **MCP** when you expect multiple integrations,
cross-framework reuse, or a consistent interface clients can extend over time.
