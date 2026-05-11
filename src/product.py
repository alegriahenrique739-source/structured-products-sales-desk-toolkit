"""Autocallable Note product definition and payoff logic."""

from dataclasses import dataclass


@dataclass
class AutocallableNote:
    """Simple yearly-observed autocallable note.

    Finance intuition:
    - Each year, if the underlying spot is at or above the autocall barrier,
      the product ends early and pays back notional plus accrued coupons.
    - If it never autocalled, the final payoff depends on the maturity spot.
    - Above the protection barrier, the investor gets 100% of notional.
    - Below the protection barrier, the investor suffers the same percentage
      loss as the underlying.
    """

    notional: float
    initial_spot: float
    maturity_years: int
    observation_years: list[int]
    autocall_barrier_percent: float
    coupon_rate: float
    protection_barrier_percent: float

    @property
    def autocall_barrier(self) -> float:
        """Spot level needed for the product to call early."""
        return self.initial_spot * self.autocall_barrier_percent

    @property
    def protection_barrier(self) -> float:
        """Spot level below which capital protection is lost at maturity."""
        return self.initial_spot * self.protection_barrier_percent

    def payoff(self, path: list[float]) -> dict:
        """Calculate the payoff for one simulated path.

        Parameters
        ----------
        path:
            Spot levels at each yearly observation date.
            Example: [95.0, 105.0, 90.0] means Year 1 spot is 95,
            Year 2 spot is 105, and Year 3 spot is 90.

        Returns
        -------
        dict
            A small result dictionary with payoff and event information.
        """
        for index, spot in enumerate(path):
            observation_year = self.observation_years[index]

            # Autocall rule: if spot is at or above 100% of initial spot,
            # the note redeems immediately with accrued coupon.
            if spot >= self.autocall_barrier:
                payoff_amount = self.notional * (
                    1 + self.coupon_rate * observation_year
                )
                return {
                    "payoff": payoff_amount,
                    "called": True,
                    "call_year": observation_year,
                    "capital_loss": False,
                }

        final_spot = path[-1]

        # If the note never called and final spot is above 60% of initial spot,
        # the investor receives the full notional back.
        if final_spot >= self.protection_barrier:
            return {
                "payoff": self.notional,
                "called": False,
                "call_year": None,
                "capital_loss": False,
            }

        # If final spot is below the protection barrier, the investor takes
        # the downside loss. Example: final spot 50 vs initial 100 means 50%
        # of notional is repaid.
        payoff_amount = self.notional * (final_spot / self.initial_spot)
        return {
            "payoff": payoff_amount,
            "called": False,
            "call_year": None,
            "capital_loss": True,
        }
