const carouselSlides = document.querySelector('.carousel-slides');
const slides = Array.from(document.querySelectorAll('.carousel-slides .slide'));
const totalSlides = slides.length;
const slidesToShow = 4; // Number of slides to display at a time

let currentSlide = 0;
let isTransitioning = false;

// Clone the first few slides and append them to the end of the carousel
slides.slice(0, slidesToShow).forEach(slide => {
    const clone = slide.cloneNode(true);
    carouselSlides.appendChild(clone);
});

function updateSlidePosition() {
    carouselSlides.style.transition = 'transform 0.8s ease';
    carouselSlides.style.transform = `translateX(-${currentSlide * (100 / slidesToShow)}%)`;
}

function nextSlide() {
    if (isTransitioning) return;
    isTransitioning = true;
    
    currentSlide++;
    updateSlidePosition();

    // If we're on the last slide (including the clones), reset back to the first set
    if (currentSlide === totalSlides) {
        setTimeout(() => {
            carouselSlides.style.transition = 'none';
            currentSlide = 0;
            updateSlidePosition();
        }, 800); // Match this delay with the transition duration (0.8s)
    }

    setTimeout(() => {
        isTransitioning = false;
    }, 800); // Transition duration
}

// Move to the next slide every 8 seconds
setInterval(nextSlide, 8000); // Change slide every 8 seconds
