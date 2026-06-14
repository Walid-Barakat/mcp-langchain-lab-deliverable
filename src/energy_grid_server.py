"""
energy_grid_server.py
A minimal custom MCP server for the energy / power-grid domain, built with FastMCP.

It exposes:
  * TOOLS     -> callable functions an agent can invoke (live-style grid data + a calculator)
  * RESOURCES -> read-only reference text an agent can pull in as context (no tool call needed)

Run standalone for a quick check:
    python src/energy_grid_server.py
The MCP client launches it as a subprocess over stdio (see the notebook).
"""
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("energy-grid")

# ----------------------------------------------------------------------------- TOOLS
@mcp.tool()
def get_grid_frequency(zone: str = "DE") -> str:
    """Return the latest (simulated) grid frequency in Hz for a bidding zone.

    Args:
        zone: Bidding-zone code, e.g. 'DE', 'FR', 'NL'.
    """
    sample = {"DE": 50.018, "FR": 49.987, "NL": 50.004}
    hz = sample.get(zone.upper(), 50.000)
    status = "nominal" if abs(hz - 50.0) <= 0.05 else "deviation"
    return f"Zone {zone.upper()}: {hz:.3f} Hz ({status}; nominal band 50.00 +/- 0.05 Hz)"

@mcp.tool()
def get_generation_mix(zone: str = "DE") -> str:
    """Return the (simulated) generation mix as percentages for a bidding zone."""
    mix = {"DE": {"wind": 31, "solar": 9, "gas": 18, "coal": 14, "nuclear": 0, "hydro": 4, "other": 24}}
    data = mix.get(zone.upper(), mix["DE"])
    return ", ".join(f"{k}: {v}%" for k, v in data.items())

@mcp.tool()
def estimate_balancing_cost(energy_mwh: float, price_eur_per_mwh: float = 85.0) -> str:
    """Estimate balancing-energy cost in EUR.

    Args:
        energy_mwh: Balancing energy volume in MWh.
        price_eur_per_mwh: Balancing price in EUR/MWh (default 85).
    """
    cost = energy_mwh * price_eur_per_mwh
    return f"{energy_mwh:.1f} MWh x {price_eur_per_mwh:.2f} EUR/MWh = {cost:,.2f} EUR"

# ------------------------------------------------------------------------- RESOURCES
@mcp.resource("energy://glossary")
def glossary() -> str:
    """Reference glossary of grid-operations terms (read-only context)."""
    return (
        "TSO: Transmission System Operator, balances supply/demand on the high-voltage grid.\n"
        "Frequency: Must stay near 50 Hz in Europe; deviations signal supply/demand imbalance.\n"
        "Balancing energy: Reserves activated to correct real-time imbalances.\n"
        "Curtailment: Deliberate reduction of renewable output when the grid cannot absorb it.\n"
        "SCADA: Supervisory Control And Data Acquisition; monitors/controls substation equipment."
    )

@mcp.resource("energy://grid-codes")
def grid_codes() -> str:
    """Reference: selected European grid-code operating limits (read-only context)."""
    return (
        "Frequency containment reserve (FCR) must respond within 30 seconds.\n"
        "Normal frequency band: 49.95 - 50.05 Hz.\n"
        "Voltage at transmission level held within +/- 10% of nominal.\n"
        "Reactive power import alarm threshold (example substation): 40 MVAr."
    )

if __name__ == "__main__":
    mcp.run(transport="stdio")
