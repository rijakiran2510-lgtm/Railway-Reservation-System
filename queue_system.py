
# ==========================================
# RAILWAY RESERVATION SYSTEM
# Queue Data Structure Implementation
# ==========================================

class Queue:

    def __init__(self):
        self.items = []

    # Add passenger at the rear
    def enqueue(self, passenger):
        self.items.append(passenger)

    # Remove passenger from the front
    def dequeue(self):

        if self.is_empty():
            return None

        return self.items.pop(0)

    # Check whether queue is empty
    def is_empty(self):
        return len(self.items) == 0

    # Return first passenger
    def front(self):

        if self.is_empty():
            return None

        return self.items[0]

    # Display all waiting passengers
    def display(self):
        return self.items.copy()

    # Return queue size
    def size(self):
        return len(self.items)


# ==========================================
# TEST QUEUE
# ==========================================

if __name__ == "__main__":

    waiting_list = Queue()

    waiting_list.enqueue("Ali")
    waiting_list.enqueue("Ahmed")
    waiting_list.enqueue("Sara")

    print("Waiting List:", waiting_list.display())

    print("First Passenger:", waiting_list.front())

    print("Promoted Passenger:", waiting_list.dequeue())

    print("Updated Waiting List:", waiting_list.display())

    print("Total Waiting:", waiting_list.size())
