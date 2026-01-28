"""
Performance testing for external JSON override functionality.

Tests the performance of:
- JSON loading from files
- Deep merge operations
- End-to-end override application
- Scalability with multiple product types
"""

import json
import logging
import os
import tempfile
import time
from pathlib import Path
from typing import Dict, Any

from src.utils import deep_merge, load_json_from_path_or_url
from src.config import ProductTypesConfig
from src.gateway import Gateway

# Configure logging
logging.basicConfig(level=logging.WARNING)  # Suppress info logs for cleaner output


def generate_test_metadata(size: str = "medium") -> Dict[str, Any]:
    """Generate test metadata of various sizes."""
    if size == "small":
        return {
            "title": "Test Product",
            "description": "Simple description",
            "keywords": ["tag1", "tag2"]
        }
    elif size == "medium":
        return {
            "title": "Test Product",
            "description": "Medium description with more content",
            "keywords": ["tag1", "tag2", "tag3", "tag4"],
            "meta": {
                "platform": "Test Platform",
                "level": "L2A",
                "instrument": "Test Instrument"
            },
            "properties": {
                "spatial": {"resolution": 10},
                "temporal": {"period": "daily"}
            }
        }
    else:  # large
        return {
            "title": "Test Product",
            "description": "Large description with extensive content " * 10,
            "keywords": [f"tag{i}" for i in range(20)],
            "meta": {
                "platform": "Test Platform",
                "level": "L2A",
                "instrument": "Test Instrument",
                "nested": {
                    "deep": {
                        "structure": {
                            "field1": "value1",
                            "field2": "value2",
                            "field3": "value3"
                        }
                    }
                }
            },
            "properties": {
                "spatial": {"resolution": 10, "crs": "EPSG:4326"},
                "temporal": {"period": "daily", "start": "2020-01-01"},
                "spectral": {"bands": [f"B{i}" for i in range(1, 13)]}
            },
            "custom_fields": {f"field{i}": f"value{i}" for i in range(20)}
        }


def benchmark_deep_merge(iterations: int = 1000):
    """Benchmark deep merge performance."""
    print(f"\n{'='*60}")
    print("DEEP MERGE PERFORMANCE")
    print(f"{'='*60}")
    
    for size in ["small", "medium", "large"]:
        base = generate_test_metadata(size)
        override = generate_test_metadata(size)
        
        start = time.perf_counter()
        for _ in range(iterations):
            result = deep_merge(base, override)
        end = time.perf_counter()
        
        total_time = (end - start) * 1000  # Convert to ms
        avg_time = total_time / iterations
        
        print(f"\n{size.upper()} metadata:")
        print(f"  Total time: {total_time:.2f} ms")
        print(f"  Per operation: {avg_time:.4f} ms")
        print(f"  Operations/sec: {1000/avg_time:.0f}")


def benchmark_json_loading(iterations: int = 100):
    """Benchmark JSON loading performance."""
    print(f"\n{'='*60}")
    print("JSON LOADING PERFORMANCE")
    print(f"{'='*60}")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        for size in ["small", "medium", "large"]:
            # Create test file
            test_data = generate_test_metadata(size)
            test_file = Path(tmpdir) / f"test_{size}.json"
            
            with open(test_file, 'w') as f:
                json.dump(test_data, f)
            
            # Benchmark loading
            start = time.perf_counter()
            for _ in range(iterations):
                result = load_json_from_path_or_url(str(test_file))
            end = time.perf_counter()
            
            total_time = (end - start) * 1000  # Convert to ms
            avg_time = total_time / iterations
            
            file_size = test_file.stat().st_size / 1024  # KB
            
            print(f"\n{size.upper()} JSON ({file_size:.1f} KB):")
            print(f"  Total time: {total_time:.2f} ms")
            print(f"  Per load: {avg_time:.4f} ms")
            print(f"  Loads/sec: {1000/avg_time:.0f}")


def benchmark_end_to_end(num_products: int = 10):
    """Benchmark end-to-end override application."""
    print(f"\n{'='*60}")
    print(f"END-TO-END OVERRIDE APPLICATION ({num_products} products)")
    print(f"{'='*60}")
    
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        
        # Create override files
        override_files = {}
        for i in range(num_products):
            override_data = generate_test_metadata("medium")
            override_file = tmpdir_path / f"override_{i}.json"
            
            with open(override_file, 'w') as f:
                json.dump(override_data, f)
            
            override_files[f"PRODUCT_{i}"] = str(override_file)
        
        # Create config
        config_data = {
            product_id: {"external_metadata": path}
            for product_id, path in override_files.items()
        }
        
        # Create dummy config file path
        config_path = tmpdir_path / "product_types.yml"
        config_path.touch()
        
        config = ProductTypesConfig(
            source=config_data,
            config_path=str(config_path)
        )
        
        # Benchmark client mode
        start = time.perf_counter()
        client_gateway = Gateway(config, mode="client")
        client_gateway.refresh_from_discovery()
        client_time = (time.perf_counter() - start) * 1000
        
        # Benchmark server mode (with overrides)
        start = time.perf_counter()
        server_gateway = Gateway(config, mode="server")
        server_gateway.refresh_from_discovery()
        server_time = (time.perf_counter() - start) * 1000
        
        overhead = server_time - client_time
        overhead_per_product = overhead / num_products
        
        print(f"\nClient mode (discovery only):")
        print(f"  Total time: {client_time:.2f} ms")
        print(f"  Per product: {client_time/num_products:.2f} ms")
        
        print(f"\nServer mode (discovery + overrides):")
        print(f"  Total time: {server_time:.2f} ms")
        print(f"  Per product: {server_time/num_products:.2f} ms")
        
        print(f"\nOverride overhead:")
        print(f"  Total: {overhead:.2f} ms")
        print(f"  Per product: {overhead_per_product:.2f} ms")
        print(f"  Overhead %: {(overhead/client_time)*100:.1f}%")


def benchmark_scalability():
    """Benchmark scalability with varying numbers of product types."""
    print(f"\n{'='*60}")
    print("SCALABILITY TESTING")
    print(f"{'='*60}")
    
    product_counts = [10, 50, 100, 500]
    
    print(f"\n{'Products':<12} {'Time (ms)':<12} {'Per Product (ms)':<18}")
    print(f"{'-'*42}")
    
    for num_products in product_counts:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            
            # Create override files
            override_files = {}
            for i in range(num_products):
                override_data = generate_test_metadata("medium")
                override_file = tmpdir_path / f"override_{i}.json"
                
                with open(override_file, 'w') as f:
                    json.dump(override_data, f)
                
                override_files[f"PRODUCT_{i}"] = str(override_file)
            
            # Create config
            config_data = {
                product_id: {"external_metadata": path}
                for product_id, path in override_files.items()
            }
            
            config_path = tmpdir_path / "product_types.yml"
            config_path.touch()
            
            config = ProductTypesConfig(
                source=config_data,
                config_path=str(config_path)
            )
            
            # Benchmark
            start = time.perf_counter()
            gateway = Gateway(config, mode="server")
            gateway.refresh_from_discovery()
            total_time = (time.perf_counter() - start) * 1000
            
            per_product = total_time / num_products
            
            print(f"{num_products:<12} {total_time:<12.2f} {per_product:<18.4f}")


def main():
    """Run all performance benchmarks."""
    print("=" * 60)
    print("PRODUCT TYPE METADATA - PERFORMANCE BENCHMARKS")
    print("=" * 60)
    
    # Run benchmarks
    benchmark_deep_merge(iterations=1000)
    benchmark_json_loading(iterations=100)
    benchmark_end_to_end(num_products=10)
    benchmark_scalability()
    
    print(f"\n{'='*60}")
    print("BENCHMARK COMPLETE")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
