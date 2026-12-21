package com.planx.coaching.scheduling.service;

/**
 * Planned boundary for the Java port of the supplied Python scheduling algorithm.
 *
 * The original implementation is preserved in docs/reference/python-scheduler.
 * Do not replace it with a simplified algorithm without explicit product approval.
 * Implement this service only after extracting the Python rules and creating
 * golden test cases for UE conversion, weekly distribution, backtracking and
 * room-conflict handling.
 */
public interface SchedulingAlgorithmPort {
    // Intentionally unimplemented: domain contract is to be designed from the
    // Python source and validated with parity tests before production use.
}
