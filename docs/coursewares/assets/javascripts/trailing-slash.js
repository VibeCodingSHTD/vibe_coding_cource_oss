// Redirect URLs without trailing slash to trailing slash version
// This fixes relative image paths when accessing /week1/course instead of /week1/course/
(function() {
    var path = window.location.pathname;
    // Check if path doesn't end with / and doesn't have a file extension
    if (!path.endsWith('/') && !path.split('/').pop().includes('.')) {
        var newUrl = window.location.protocol + '//' + window.location.host + path + '/' + window.location.search + window.location.hash;
        window.location.replace(newUrl);
    }
})();
