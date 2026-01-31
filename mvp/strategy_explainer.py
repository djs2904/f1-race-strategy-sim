"""
AI STRATEGY EXPLANATION ENGINE
===============================
Provides human-readable explanations for AI pit strategy decisions.
"""

import pandas as pd


class StrategyExplainer:
    """Explains AI strategy decisions in plain English."""
    
    def __init__(self):
        self.tire_characteristics = {
            "Soft": {"longevity": "Low", "peak_laps": 8, "advantage": "Fastest pace"},
            "Medium": {"longevity": "Medium", "peak_laps": 12, "advantage": "Balanced"},
            "Hard": {"longevity": "High", "peak_laps": 15, "advantage": "Durability"},
            "Intermediate": {"longevity": "Very High", "peak_laps": 18, "advantage": "Wet weather grip", "weather": "wet"},
            "Wet": {"longevity": "Highest", "peak_laps": 20, "advantage": "Wet weather performance", "weather": "wet"}
        }
    
    def explain_pit_strategy(self, strategy, total_laps=58, circuit_name="Unknown"):
        """
        Generate human-readable explanation of pit strategy.
        
        Args:
            strategy: List of pit stops [{'lap': 0, 'compound': 'Soft'}, ...]
            total_laps: Total laps in race
            circuit_name: Name of circuit
        
        Returns:
            Dictionary with explanation sections
        """
        explanation = {
            'overview': self._generate_overview(strategy, total_laps),
            'stint_analysis': self._analyze_stints(strategy, total_laps),
            'strategic_reasoning': self._explain_reasoning(strategy, total_laps, circuit_name),
            'risk_factors': self._identify_risks(strategy, total_laps),
            'advantages': self._explain_advantages(strategy)
        }
        
        return explanation
    
    def _generate_overview(self, strategy, total_laps):
        """Generate high-level strategy overview."""
        num_stops = len([s for s in strategy if s['lap'] > 0])
        
        if num_stops == 0:
            overview = "1-stop strategy: Start and finish on same tires"
        elif num_stops == 1:
            overview = f"1-stop strategy: Single pit stop mid-race to change tires"
        elif num_stops == 2:
            overview = f"2-stop strategy: Two pit stops for aggressive pace management"
        else:
            overview = f"{num_stops}-stop strategy: Multiple tires changes for maximum flexibility"
        
        return overview
    
    def _analyze_stints(self, strategy, total_laps):
        """Analyze each stint (period on same tire)."""
        stints = []
        
        for i, stop in enumerate(strategy):
            stint = {
                'number': i + 1,
                'compound': stop['compound'],
                'start_lap': stop['lap'],
            }
            
            # Find end lap (next stop or race end)
            if i < len(strategy) - 1:
                stint['end_lap'] = strategy[i + 1]['lap']
                stint['length'] = strategy[i + 1]['lap'] - stop['lap']
            else:
                stint['end_lap'] = total_laps
                stint['length'] = total_laps - stop['lap']
            
            # Add tire analysis
            tire_info = self.tire_characteristics[stop['compound']]
            stint['analysis'] = self._analyze_tire_stint(
                tire_info, stint['length'], tire_info['peak_laps']
            )
            
            stints.append(stint)
        
        return stints
    
    def _analyze_tire_stint(self, tire_info, stint_length, peak_laps):
        """Analyze performance of tire during stint."""
        if stint_length <= peak_laps:
            return f"Peak performance throughout. {tire_info['advantage'].lower()}."
        elif stint_length <= peak_laps + 5:
            return f"Mostly at peak. Slight degradation towards end."
        elif stint_length <= peak_laps + 10:
            return f"Moderate degradation. {tire_info['longevity']} longevity helps."
        else:
            return f"Significant degradation. High-risk but possible."
    
    def _explain_reasoning(self, strategy, total_laps, circuit_name):
        """Explain the strategic logic behind pit stops."""
        reasons = []
        
        # Check if wet weather strategy
        is_wet = any(tire in ['Intermediate', 'Wet'] for stop in strategy for tire in [stop['compound']])
        
        for i, stop in enumerate(strategy):
            if stop['lap'] == 0:
                if is_wet:
                    reasons.append(f"**Starting Tire**: {stop['compound']} chosen for optimal grip in wet conditions")
                else:
                    reasons.append(f"**Starting Tire**: {stop['compound']} chosen for optimal initial pace")
                continue
            
            race_progress = (stop['lap'] / total_laps) * 100
            
            # Check if transitioning between dry and wet
            prev_compound = strategy[i-1]['compound']
            wet_transition = (prev_compound in ['Intermediate', 'Wet']) != (stop['compound'] in ['Intermediate', 'Wet'])
            
            if wet_transition and stop['compound'] in ['Intermediate', 'Wet']:
                reasons.append(
                    f"**Lap {stop['lap']} (Wet transition)**: Switching to {stop['compound']} "
                    f"as track conditions worsen. Better grip and safety in wet."
                )
            elif wet_transition and stop['compound'] in ['Soft', 'Medium', 'Hard']:
                reasons.append(
                    f"**Lap {stop['lap']} (Drying track)**: Switching to {stop['compound']} "
                    f"as track is drying out. Slick compound for improved pace."
                )
            # Undercut window analysis
            elif 25 <= race_progress <= 35:
                reasons.append(
                    f"**Lap {stop['lap']} (Undercut Window ~25%)**: "
                    f"Pitting early to undercut traffic. Switch to {stop['compound']} "
                    f"for renewed pace and track position."
                )
            elif 55 <= race_progress <= 70:
                reasons.append(
                    f"**Lap {stop['lap']} (Mid-Race ~{race_progress:.0f}%)**: "
                    f"Pit to refresh tires before the race crunch. Fresh {stop['compound']} "
                    f"for final push."
                )
            elif race_progress > 85:
                reasons.append(
                    f"**Lap {stop['lap']} (Late Push ~{race_progress:.0f}%)**: "
                    f"Final pit stop for {stop['compound']} to attack in closing laps. "
                    f"Higher risk, higher reward strategy."
                )
            else:
                reasons.append(
                    f"**Lap {stop['lap']}**: Pit for {stop['compound']} to maintain pace "
                    f"and manage tire strategy."
                )
        
        return reasons
    
    def _identify_risks(self, strategy, total_laps):
        """Identify potential risks in strategy."""
        risks = []
        
        num_stops = len([s for s in strategy if s['lap'] > 0])
        
        if num_stops >= 2:
            risks.append("⚠️ **Multiple Stops**: More pit time lost. Recovery must be fast.")
        
        for stop in strategy:
            if stop['lap'] > 0:
                remaining_laps = total_laps - stop['lap']
                if remaining_laps < 5:
                    risks.append(f"⚠️ **Late Stop at Lap {stop['lap']}**: Very few laps to recover. "
                               f"Only {remaining_laps} laps remain.")
                elif remaining_laps < 15:
                    risks.append(f"⚠️ **Tight Finish**: Stop at Lap {stop['lap']} leaves only "
                               f"{remaining_laps} laps. Tire must hold.")
        
        # Check for unsafe tire choices
        for i in range(1, len(strategy)):
            if strategy[i]['compound'] == strategy[i-1]['compound']:
                risks.append(f"⚠️ **Same Compound Used**: Switching from "
                           f"{strategy[i-1]['compound']} to {strategy[i]['compound']}. "
                           f"Consider tire degradation profile.")
        
        if not risks:
            risks.append("✅ **Low Risk Strategy**: Well-balanced pit stops with good margins.")
        
        return risks
    
    def _explain_advantages(self, strategy):
        """Explain advantages of this strategy."""
        advantages = []
        
        # Tire variety analysis
        compounds_used = set([s['compound'] for s in strategy])
        if len(compounds_used) >= 2:
            advantages.append(
                f"💡 **Tire Variety**: Using {', '.join(sorted(compounds_used))} provides "
                f"flexibility and track position opportunities."
            )
        
        # Stop count
        num_stops = len([s for s in strategy if s['lap'] > 0])
        if num_stops == 1:
            advantages.append(
                "💡 **Minimal Stops**: Only one pit stop minimizes lost time in pit lane."
            )
        elif num_stops == 2:
            advantages.append(
                "💡 **Balanced Approach**: Two stops balance pace and pit time loss well."
            )
        
        # Starting tire advantage
        if strategy[0]['compound'] == 'Medium':
            advantages.append(
                "💡 **Medium Start**: Balanced approach for clean air and race control."
            )
        elif strategy[0]['compound'] == 'Soft':
            advantages.append(
                "💡 **Soft Start**: Aggressive! Maximizes early pace and qualifying effect."
            )
        elif strategy[0]['compound'] == 'Hard':
            advantages.append(
                "💡 **Hard Start**: Conservative approach, great for safety and end-of-race pace."
            )
        
        if not advantages:
            advantages.append("✅ **Solid Strategy**: Safe and reliable approach.")
        
        return advantages
    
    def generate_comparison_text(self, user_strategy, ai_strategy, user_time, ai_time):
        """
        Generate comparison between user and AI strategies.
        
        Returns:
            Markdown-formatted comparison text
        """
        user_stops = len([s for s in user_strategy if s['lap'] > 0])
        ai_stops = len([s for s in ai_strategy if s['lap'] > 0])
        time_diff = ai_time - user_time
        percent_diff = (time_diff / user_time) * 100 if user_time > 0 else 0
        
        comparison = f"""
### Strategy Comparison

**Your Strategy**: {user_stops} stop(s)
```
{self._format_strategy(user_strategy)}
```

**AI Strategy**: {ai_stops} stop(s)
```
{self._format_strategy(ai_strategy)}
```

### Performance Delta
- **Time Difference**: {abs(time_diff):.2f}s ({'AI faster' if time_diff > 0 else 'You faster'})
- **Percentage**: {abs(percent_diff):.1f}%
"""
        
        return comparison
    
    def _format_strategy(self, strategy):
        """Format strategy as readable text."""
        lines = []
        for stop in strategy:
            if stop['lap'] == 0:
                lines.append(f"Start: {stop['compound']}")
            else:
                lines.append(f"Lap {stop['lap']}: → {stop['compound']}")
        return "\n".join(lines)


if __name__ == "__main__":
    explainer = StrategyExplainer()
    
    # Test with sample strategy
    test_strategy = [
        {'lap': 0, 'compound': 'Medium'},
        {'lap': 25, 'compound': 'Hard'}
    ]
    
    explanation = explainer.explain_pit_strategy(test_strategy, 58, "Abu Dhabi")
    
    print("\n" + "="*60)
    print("STRATEGY EXPLANATION TEST")
    print("="*60)
    print(f"\nOverview: {explanation['overview']}")
    print(f"\nStint Analysis:")
    for stint in explanation['stint_analysis']:
        print(f"  Stint {stint['number']}: {stint['compound']} (Lap {stint['start_lap']}-{stint['end_lap']})")
        print(f"    → {stint['analysis']}")
    print(f"\nStrategic Reasoning:")
    for reason in explanation['strategic_reasoning']:
        print(f"  {reason}")
    print(f"\nRisk Factors:")
    for risk in explanation['risk_factors']:
        print(f"  {risk}")
    print(f"\nAdvantages:")
    for adv in explanation['advantages']:
        print(f"  {adv}")
