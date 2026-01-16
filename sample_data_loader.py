"""
Sample Data Loader for Testing
WHY: Generates realistic test data for 12+ months of ionizer measurements
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from database.db_setup import get_connection
from models.ionizer import Ionizer, IonizerMeasurement
from datetime import datetime, timedelta
import random

def generate_sample_data():
    """
    Generate sample ionizers and 12 months of measurement data
    WHY: Allows immediate testing of reports and charts
    """
    print("=" * 60)
    print("ESD Portal - Sample Data Generator")
    print("=" * 60)
    
    # Sample ionizers to create
    ionizers = [
        {
            'ionizer_id': 'ION-001',
            'location': 'Assembly Line 1',
            'model': 'StaticMaster XL-PRO'
        },
        {
            'ionizer_id': 'ION-002',
            'location': 'QC Laboratory',
            'model': 'StaticMaster XL-PRO'
        },
        {
            'ionizer_id': 'ION-003',
            'location': 'Packaging Area',
            'model': 'IonFlow 50'
        },
        {
            'ionizer_id': 'ION-004',
            'location': 'Rework Station',
            'model': 'IonFlow 50'
        }
    ]
    
    # Register ionizers
    print("\n1. Registering ionizers...")
    for ion in ionizers:
        success, message = Ionizer.create(
            ion['ionizer_id'],
            ion['location'],
            ion['model']
        )
        print(f"   {ion['ionizer_id']}: {message}")
    
    # Generate 12 months of data
    print("\n2. Generating 12 months of monthly measurements...")
    
    # Start from 12 months ago
    start_date = datetime.now() - timedelta(days=365)
    
    total_measurements = 0
    failed_measurements = 0
    
    for month in range(12):
        measurement_date = start_date + timedelta(days=30 * month)
        date_str = measurement_date.strftime('%Y-%m-%d')
        
        print(f"\n   Month {month + 1}: {date_str}")
        
        for ion in ionizers:
            # Generate realistic values with some variation
            # Most values are within spec, but some fail
            
            # Base values depend on ionizer performance
            if ion['ionizer_id'] == 'ION-001':
                # Good performer - all within spec
                decay_pos = random.uniform(4.0, 7.0)
                decay_neg = random.uniform(4.0, 7.0)
                balance_pos = random.uniform(-30, 30)
                balance_neg = random.uniform(-30, 30)
                
            elif ion['ionizer_id'] == 'ION-002':
                # Degrading performer - starts good, gets worse
                degradation = month * 0.3  # Increases over time
                decay_pos = random.uniform(5.0, 7.0 + degradation)
                decay_neg = random.uniform(5.0, 7.0 + degradation)
                balance_pos = random.uniform(-20, 20 + degradation * 5)
                balance_neg = random.uniform(-20, 20 + degradation * 5)
                
            elif ion['ionizer_id'] == 'ION-003':
                # Borderline performer - some failures
                decay_pos = random.uniform(6.0, 11.0)  # Sometimes fails
                decay_neg = random.uniform(6.0, 11.0)
                balance_pos = random.uniform(-40, 40)
                balance_neg = random.uniform(-40, 40)
                
            else:  # ION-004
                # Consistent performer with occasional spike
                if month == 7:  # One bad month
                    decay_pos = random.uniform(11.0, 15.0)  # Failed
                    decay_neg = random.uniform(11.0, 15.0)
                    balance_pos = random.uniform(-60, 60)
                    balance_neg = random.uniform(-60, 60)
                else:
                    decay_pos = random.uniform(4.5, 6.5)
                    decay_neg = random.uniform(4.5, 6.5)
                    balance_pos = random.uniform(-25, 25)
                    balance_neg = random.uniform(-25, 25)
            
            # Round to 1 decimal place
            decay_pos = round(decay_pos, 1)
            decay_neg = round(decay_neg, 1)
            balance_pos = round(balance_pos, 1)
            balance_neg = round(balance_neg, 1)
            
            # Save measurement
            success, message = IonizerMeasurement.create(
                ion['ionizer_id'],
                date_str,
                'Monthly',
                decay_pos,
                decay_neg,
                balance_pos,
                balance_neg
            )
            
            if success:
                total_measurements += 1
                
                # Check if failed
                if (decay_pos > 10 or decay_neg > 10 or 
                    balance_pos < -50 or balance_pos > 50 or
                    balance_neg < -50 or balance_neg > 50):
                    failed_measurements += 1
                    print(f"      {ion['ionizer_id']}: FAIL - Decay: +{decay_pos}/-{decay_neg}s, Balance: +{balance_pos}/-{balance_neg}V")
                else:
                    print(f"      {ion['ionizer_id']}: PASS - Decay: +{decay_pos}/-{decay_neg}s, Balance: +{balance_pos}/-{balance_neg}V")
            else:
                print(f"      {ion['ionizer_id']}: ERROR - {message}")
    
    # Add some quarterly measurements
    print("\n3. Generating quarterly measurements...")
    
    for quarter in range(4):
        measurement_date = start_date + timedelta(days=90 * quarter)
        date_str = measurement_date.strftime('%Y-%m-%d')
        
        print(f"\n   Quarter {quarter + 1}: {date_str}")
        
        # Only ION-001 and ION-002 have quarterly checks
        for ion_id in ['ION-001', 'ION-002']:
            decay_pos = round(random.uniform(4.5, 6.5), 1)
            decay_neg = round(random.uniform(4.5, 6.5), 1)
            balance_pos = round(random.uniform(-25, 25), 1)
            balance_neg = round(random.uniform(-25, 25), 1)
            
            success, message = IonizerMeasurement.create(
                ion_id,
                date_str,
                'Quarterly',
                decay_pos,
                decay_neg,
                balance_pos,
                balance_neg
            )
            
            if success:
                total_measurements += 1
                print(f"      {ion_id}: PASS - Decay: +{decay_pos}/-{decay_neg}s, Balance: +{balance_pos}/-{balance_neg}V")
    
    # Add annual measurement
    print("\n4. Generating annual measurement...")
    
    annual_date = start_date.strftime('%Y-%m-%d')
    
    for ion in ionizers:
        decay_pos = round(random.uniform(5.0, 7.0), 1)
        decay_neg = round(random.uniform(5.0, 7.0), 1)
        balance_pos = round(random.uniform(-20, 20), 1)
        balance_neg = round(random.uniform(-20, 20), 1)
        
        success, message = IonizerMeasurement.create(
            ion['ionizer_id'],
            annual_date,
            'Annually',
            decay_pos,
            decay_neg,
            balance_pos,
            balance_neg
        )
        
        if success:
            total_measurements += 1
            print(f"      {ion['ionizer_id']}: PASS - Decay: +{decay_pos}/-{decay_neg}s, Balance: +{balance_pos}/-{balance_neg}V")
    
    # Summary
    print("\n" + "=" * 60)
    print("Sample Data Generation Complete!")
    print("=" * 60)
    print(f"\nSummary:")
    print(f"  Ionizers registered: {len(ionizers)}")
    print(f"  Total measurements: {total_measurements}")
    print(f"  Failed measurements: {failed_measurements}")
    print(f"  Pass rate: {((total_measurements - failed_measurements) / total_measurements * 100):.1f}%")
    print(f"\nYou can now:")
    print(f"  1. View data entry page and see existing measurements")
    print(f"  2. Generate performance reports with 12 months of trend data")
    print(f"  3. Generate checklist reports to see PASS/FAIL analysis")
    print(f"\nStart the server with: python app.py")
    print("=" * 60)


if __name__ == '__main__':
    # Check if database exists
    db_path = os.path.join(os.path.dirname(__file__), 'database', 'esd_data.db')
    
    if not os.path.exists(db_path):
        print("Database not found. Initializing...")
        from database.db_setup import init_database, seed_specification_limits
        init_database()
        seed_specification_limits()
        print("Database initialized!\n")
    
    # Generate sample data
    generate_sample_data()