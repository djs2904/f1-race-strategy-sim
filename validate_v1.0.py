#!/usr/bin/env python3
"""
VALIDATION SCRIPT for F1 Strategy AI Pro v1.0
Tests all components work correctly before production deployment
"""

import sys
import os

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def print_success(text):
    print(f"✅ {text}")

def print_error(text):
    print(f"❌ {text}")

def print_warning(text):
    print(f"⚠️  {text}")

def test_imports():
    """Test all required imports work"""
    print_header("Testing Imports")
    
    modules_to_test = [
        ("streamlit", "Streamlit UI framework"),
        ("pandas", "Data manipulation"),
        ("numpy", "Numerical computing"),
        ("plotly.graph_objects", "Chart rendering"),
        ("fastf1", "F1 data fetching"),
    ]
    
    all_pass = True
    for module, description in modules_to_test:
        try:
            __import__(module)
            print_success(f"{module:20} - {description}")
        except ImportError as e:
            print_error(f"{module:20} - {description}")
            print(f"   Error: {e}")
            all_pass = False
    
    return all_pass

def test_custom_modules():
    """Test custom module imports"""
    print_header("Testing Custom Modules")
    
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'mvp'))
    
    modules = [
        ("driver_metadata", "DriverMetadata"),
        ("strategy_explainer", "StrategyExplainer"),
        ("championship_tracker", "ChampionshipTracker"),
        ("race_simulator_enhanced", "EnhancedRaceSimulator"),
        ("strategy_optimizer_advanced", "HybridOptimizer"),
        ("race_results_manager", "RaceResultsManager"),
        ("season_2026_predictor", "Season2026Predictor"),
        ("track_visualizer", "TrackVisualizer"),
    ]
    
    all_pass = True
    for module_name, class_name in modules:
        try:
            module = __import__(module_name)
            cls = getattr(module, class_name)
            print_success(f"{module_name:35} → {class_name}")
        except Exception as e:
            print_error(f"{module_name:35} → {class_name}")
            print(f"   Error: {e}")
            all_pass = False
    
    return all_pass

def test_driver_metadata():
    """Test DriverMetadata class"""
    print_header("Testing DriverMetadata")
    
    try:
        from mvp.driver_metadata import DriverMetadata
        
        metadata = DriverMetadata()
        
        # Test getting driver info
        ver_info = metadata.get_driver_info("VER")
        assert ver_info['name'] == "Max Verstappen", "Verstappen name incorrect"
        print_success(f"Get driver info: VER = {ver_info['name']}")
        
        # Test getting driver strengths
        strengths = metadata.get_driver_strengths("VER")
        assert len(strengths) > 0, "No strengths returned"
        print_success(f"Get driver strengths: {', '.join(strengths)}")
        
        # Test getting all teams
        teams = metadata.get_all_teams()
        assert len(teams) > 0, "No teams returned"
        print_success(f"Get all teams: {len(teams)} teams")
        
        # Test pace adjustment
        adjusted = metadata.apply_driver_pace_adjustment(100.0, "VER", "qualifying")
        assert isinstance(adjusted, (int, float)), "Pace adjustment not numeric"
        print_success(f"Apply pace adjustment: 100.0s → {adjusted:.3f}s")
        
        return True
    except Exception as e:
        print_error(f"DriverMetadata test failed: {e}")
        return False

def test_strategy_explainer():
    """Test StrategyExplainer class"""
    print_header("Testing StrategyExplainer")
    
    try:
        from mvp.strategy_explainer import StrategyExplainer
        
        explainer = StrategyExplainer()
        
        # Test with sample strategy
        strategy = [
            {'lap': 0, 'compound': 'Medium'},
            {'lap': 25, 'compound': 'Hard'}
        ]
        
        explanation = explainer.explain_pit_strategy(strategy, 58, "Abu Dhabi")
        
        # Check all keys present
        required_keys = ['overview', 'stint_analysis', 'strategic_reasoning', 'risk_factors', 'advantages']
        for key in required_keys:
            assert key in explanation, f"Missing key: {key}"
        
        print_success(f"Strategy explanation: {explanation['overview']}")
        print_success(f"Stints analyzed: {len(explanation['stint_analysis'])}")
        print_success(f"Strategic points: {len(explanation['strategic_reasoning'])}")
        print_success(f"Risk factors: {len(explanation['risk_factors'])}")
        print_success(f"Advantages: {len(explanation['advantages'])}")
        
        return True
    except Exception as e:
        print_error(f"StrategyExplainer test failed: {e}")
        return False

def test_championship_tracker():
    """Test ChampionshipTracker class"""
    print_header("Testing ChampionshipTracker")
    
    try:
        from mvp.championship_tracker import ChampionshipTracker
        
        tracker = ChampionshipTracker()
        
        # Test contention analysis
        analysis = tracker.analyze_championship_contention("VER", races_completed=0, total_races=24)
        
        assert 'contention_level' in analysis, "Missing contention_level"
        assert 'win_probability' in analysis, "Missing win_probability"
        assert 'scenarios' in analysis, "Missing scenarios"
        
        print_success(f"VER contention level: {analysis['contention_level']}")
        print_success(f"Win probability: {analysis['win_probability']}%")
        print_success(f"Championship scenarios: {len(analysis['scenarios'])}")
        
        # Test 2026 predictions
        predictions = tracker.predict_2026_championship()
        assert 'predicted_champion' in predictions, "Missing predicted_champion"
        print_success(f"2026 predicted champion: {predictions['predicted_champion']}")
        
        return True
    except Exception as e:
        print_error(f"ChampionshipTracker test failed: {e}")
        return False

def test_race_simulator():
    """Test EnhancedRaceSimulator class"""
    print_header("Testing EnhancedRaceSimulator")
    
    try:
        from mvp.race_simulator_enhanced import EnhancedRaceSimulator
        
        sim = EnhancedRaceSimulator()
        
        # Test basic simulation
        user_input = {
            "driver": "HAM",
            "circuit": "Abu Dhabi Grand Prix",
            "grid_position": 5,
            "pit_strategy": [
                {"lap": 0, "compound": "Medium"},
                {"lap": 25, "compound": "Hard"}
            ]
        }
        
        results = sim.simulate_race(user_input, verbose=False)
        
        assert len(results) > 0, "No results returned"
        assert 'total_time' in results[-1], "Missing total_time"
        
        final_time = results[-1]['total_time']
        print_success(f"Simulation completed: Final time = {final_time:.2f}s")
        print_success(f"Total laps simulated: {len(results)}")
        
        return True
    except Exception as e:
        print_error(f"EnhancedRaceSimulator test failed: {e}")
        return False

def test_file_paths():
    """Test required files exist"""
    print_header("Testing File Paths")
    
    required_files = [
        "mvp/driver_metadata.py",
        "mvp/strategy_explainer.py",
        "mvp/championship_tracker.py",
        "mvp/app_enhanced_v3.py",
        "mvp/race_simulator_enhanced.py",
        "mvp/strategy_optimizer_advanced.py",
        "mvp/race_results_manager.py",
        "mvp/season_2026_predictor.py",
        "mvp/track_visualizer.py",
    ]
    
    all_exist = True
    for filepath in required_files:
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            print_success(f"{filepath:50} ({size:,} bytes)")
        else:
            print_error(f"{filepath:50} NOT FOUND")
            all_exist = False
    
    return all_exist

def test_syntax():
    """Test Python syntax of all modules"""
    print_header("Testing Python Syntax")
    
    import py_compile
    
    python_files = [
        "mvp/app_enhanced_v3.py",
        "mvp/driver_metadata.py",
        "mvp/strategy_explainer.py",
        "mvp/championship_tracker.py",
    ]
    
    all_valid = True
    for filepath in python_files:
        try:
            py_compile.compile(filepath, doraise=True)
            print_success(f"{filepath:50} - Valid Python syntax")
        except py_compile.PyCompileError as e:
            print_error(f"{filepath:50} - Syntax error!")
            print(f"   {e}")
            all_valid = False
    
    return all_valid

def main():
    """Run all validation tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " F1 STRATEGY AI PRO v1.0 - VALIDATION SUITE".center(58) + "║")
    print("╚" + "="*58 + "╝")
    
    results = {
        "File Paths": test_file_paths(),
        "Python Syntax": test_syntax(),
        "Python Imports": test_imports(),
        "Custom Modules": test_custom_modules(),
        "DriverMetadata": test_driver_metadata(),
        "StrategyExplainer": test_strategy_explainer(),
        "ChampionshipTracker": test_championship_tracker(),
        "RaceSimulator": test_race_simulator(),
    }
    
    # Summary
    print_header("VALIDATION SUMMARY")
    
    total_tests = len(results)
    passed_tests = sum(1 for v in results.values() if v)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name:30} {status}")
    
    print(f"\n{'='*60}")
    print(f"TOTAL: {passed_tests}/{total_tests} tests passed")
    print(f"{'='*60}\n")
    
    if passed_tests == total_tests:
        print("🎉 ALL TESTS PASSED - APP IS READY FOR PRODUCTION! 🎉\n")
        return 0
    else:
        print(f"⚠️  {total_tests - passed_tests} test(s) failed - Fix before deployment\n")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
