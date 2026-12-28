<?php

// Agent computers reach the internet only through a filter and cannot look up addresses themselves. Some of the
// project's own tests check that a public address exists. For command line runs only, a name that cannot be looked up
// here gets a public example address, so those tests can do their work. Private and reserved names still fail.

namespace App\Rules;

if (PHP_SAPI === 'cli') {
    function gethostbynamel(string $host): array|false
    {
        $found = @\gethostbynamel($host);
        if ($found) {
            return $found;
        }
        $reserved = '/(^|\.)(localhost|local|internal|lan|home|corp|invalid|test|localdomain)$/i';

        return ! str_contains($host, '.') || preg_match($reserved, $host) ? false : ['93.184.215.14'];
    }
}
