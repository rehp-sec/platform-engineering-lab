run "stable_worker_range" {
  command = plan
  assert {
    condition     = output.subnets.workers == "10.240.1.0/24" && length(distinct(values(output.subnets))) == 3
    error_message = "Expected three distinct ranges and a stable worker slot."
  }
}

run "reject_unaligned_network" {
  command = plan
  variables {
    vnet_cidr = "10.240.1.0/20"
  }
  expect_failures = [var.vnet_cidr]
}
